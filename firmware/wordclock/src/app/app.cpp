#include "app.h"

#include <Wire.h>
#include <esp_random.h>
#include <esp_system.h>
#include <esp_task_wdt.h>
#include <stdarg.h>
#include <sys/time.h>

#include "../core/brightness.h"
#include "../core/dcf77.h"
#include "../core/eventlog.h"
#include "../core/frame.h"
#include "../core/germantime.h"
#include "../core/jsonesc.h"
#include "../core/schedule.h"
#include "../core/timekeeper.h"
#include "../core/timer.h"
#include "../core/tuning.h"
#include "../hw/button.h"
#include "../hw/dcf_pin.h"
#include "../hw/leds.h"
#include "../hw/light_bh1750.h"
#include "../hw/net.h"
#include "../hw/rtc_ds3231.h"
#include "../hw/store.h"
#include "../hw/updater.h"
#include "../hw/web.h"
#include "config.h"
#include "version_info.h"

namespace app {
namespace {

eventlog::Log events;
settings::Settings cfg;

// time
timekeeper::Keeper keeper;
bool timeValid = false;
int64_t nowUtc = 0;
uint32_t lastTimeReadMs = 0;

// shown on the page; filled in by the display, updater, DCF77 and test parts
float brightnessPct = 0;
String lastCheck, lastCheckResult;
bool listening = false;
String testMode;
const char* resetText = "";

// internet time
bool ntpEverTried = false, ntpLastOk = false;
uint32_t ntpLastTryS = 0;

// display
struct Content {
  words::KeySet keys;
  bool birthday;
  uint8_t level;
  bool cap;               // apply the current cap (off only for the current test's 10 LEDs)
  int8_t currentPhase;    // current test: 0 red, 1 green, 2 blue, 3 dark; -1 = normal
};

// test mode (from the page)
enum class Test { None, Words, Greeting, Current, Dcf };
Test test = Test::None;
uint32_t testStartMs = 0;
constexpr uint32_t TEST_MAX_MS = 5UL * 60UL * 1000UL;
frame::Rgb lastOut[grid::LED_COUNT], fadeFrom[grid::LED_COUNT], target[grid::LED_COUNT], out[grid::LED_COUNT];
words::KeySet curKeys;
bool curBirthday = false, fading = false, firstFrame = true;
uint32_t fadeStartMs = 0, lastFrameMs = 0;
constexpr uint32_t FADE_MS = 1000;
brightness::Easer easer;
float previewPct = 0;
timer::Window previewWindow, dotFlashWindow;
#if defined(WORDCLOCK_DEV_CAP)
constexpr float CAP_MA = tuning::DEV_CAP_MA;
#else
constexpr float CAP_MA = tuning::CAP_MA;
#endif

// DCF77
dcf77::Decoder decoder;
schedule::DcfPlanner planner;
constexpr uint32_t DCF_TEST_MS = 10UL * 60UL * 1000UL;
#if defined(WORDCLOCK_DCF_INJECT)
constexpr bool INJECT_ACTIVE_HIGH = true;  // flip to test the inverted signal
int64_t injectBaseUtc = 0;
uint32_t injectStartMs = 0, injectMinute = UINT32_MAX;
uint8_t injectBits[60];
#endif

// daily update check
uint32_t updateDayYmd = 0;
int updateMinute = 0;

// light
bool lightOk = false;
float lux = 0;
uint32_t lastSecondMs = 0;
uint32_t lastReportMs = 0;

const char* resetReason() {
  switch (esp_reset_reason()) {
    case ESP_RST_POWERON: return "power on";
    case ESP_RST_SW: return "restart";
    case ESP_RST_PANIC: return "crash";
    case ESP_RST_INT_WDT:
    case ESP_RST_TASK_WDT:
    case ESP_RST_WDT: return "watchdog";
    case ESP_RST_BROWNOUT: return "brownout";
    case ESP_RST_DEEPSLEEP: return "deep sleep";
    default: return "other";
  }
}

const char* sourceName(store::Source s) {
  static const char* names[] = {"none", "rtc", "internet", "dcf77", "phone"};
  return names[static_cast<int>(s)];
}

void readTime() {
  int64_t utc = 0;
  bool stopped = false;
  const bool ok = rtc::read(utc, stopped);
  const bool wasAnswering = keeper.rtcAnswering();
  keeper.onRtcRead(ok, utc, stopped, time(nullptr));
  int64_t sys;
  if (keeper.systemNeedsSet(sys)) {
    timeval tv{static_cast<time_t>(sys), 0};
    settimeofday(&tv, nullptr);
  }
  if (wasAnswering != keeper.rtcAnswering())
    logEvent(keeper.rtcAnswering() ? "DS3231 answering" : "DS3231 not answering: using the system clock");
  timeValid = keeper.valid();
  nowUtc = keeper.now();
}

void setTime(int64_t utc, store::Source source) {
  timeval tv{static_cast<time_t>(utc), 0};
  settimeofday(&tv, nullptr);
  keeper.onSync(utc);
  const bool written = rtc::write(utc);
  store::setLastSync(utc, source);
  logEvent("time set by %s%s", sourceName(source), written ? "" : " (DS3231 write failed)");
  readTime();
}

String esc(const String& s) {
  char out[200];
  jsonesc::escape(s.c_str(), out, sizeof(out));
  return String(out);
}

void report() {
  if (timeValid) {
    const germantime::Local l = germantime::toLocal(nowUtc);
    Serial.printf("[%lu] %04d-%02d-%02d %02d:%02d:%02d %s, lux %.1f%s\n", millis() / 1000, l.civil.year,
                  l.civil.month, l.civil.day, l.civil.hour, l.civil.minute, l.civil.second, l.cest ? "CEST" : "CET",
                  lux, lightOk ? "" : " (no sensor)");
  } else {
    Serial.printf("[%lu] time not valid, lux %.1f%s\n", millis() / 1000, lux, lightOk ? "" : " (no sensor)");
  }
}

void internetTime() {
  const uint32_t up = millis() / 1000;
  if (net::homeUp() && schedule::ntpDue(up, ntpEverTried, ntpLastTryS, ntpLastOk)) {
    net::startNtp();
    ntpEverTried = true;
    ntpLastTryS = up;
    ntpLastOk = false;
  }
  int64_t utc;
  if (net::ntpPoll(utc)) {
    ntpLastOk = true;
    setTime(utc, store::Source::Internet);
  }
}

String runUpdateCheck() {
  String message;
  const updater::Result r = updater::check(message);
  const germantime::Local l = germantime::toLocal(nowUtc);
  char when[16];
  snprintf(when, sizeof(when), "%02d.%02d. %02d:%02d", l.civil.day, l.civil.month, l.civil.hour, l.civil.minute);
  lastCheck = timeValid ? when : "";
  lastCheckResult = message;
  logEvent("update check: %s", message.c_str());
  if (r == updater::Result::Installed) {
    delay(500);
    ESP.restart();
  }
  return message;
}

void dailyUpdate() {
  if (!timeValid || !net::homeUp() || !cfg.autoUpdate || listening) return;
  const germantime::Civil c = germantime::toLocal(nowUtc).civil;
  const uint32_t ymd = static_cast<uint32_t>(c.year * 10000 + c.month * 100 + c.day);
  if (ymd != updateDayYmd) {
    updateDayYmd = ymd;
    updateMinute = schedule::updateMinute(esp_random());
  }
  if (schedule::updateDue(ymd, c.hour * 60 + c.minute, store::lastUpdateCheckYmd(), updateMinute)) {
    store::setLastUpdateCheckYmd(ymd);
    runUpdateCheck();
  }
}

void stopTest(const char* why) {
  if (test == Test::None) return;
  logEvent("test %s %s", testMode.c_str(), why);
  test = Test::None;
  testMode = "";
}

Content content(uint32_t ms) {
  Content c{words::KeySet(), false, frame::levelFor(50), true, -1};
#if defined(WORDCLOCK_SOAK)
  c.keys.add(static_cast<grid::Key>((ms / 2000) % grid::KEY_COUNT));
  c.level = frame::levelFor(30);
  return c;
#endif
  if (dotFlashWindow.on(ms)) {  // factory reset armed: blink the corner dots
    if ((ms / 250) % 2 == 0)
      for (int k = grid::D1; k <= grid::D4; ++k) c.keys.add(static_cast<grid::Key>(k));
    return c;
  }
  const bool previewing = previewWindow.on(ms);
  c.level = frame::levelFor(previewing ? previewPct : brightnessPct);
  if (timeValid) {
    const germantime::Civil l = germantime::toLocal(nowUtc).civil;
    c.keys = words::keysFor(l.hour, l.minute, cfg.style, cfg.sisch);
    c.birthday = settings::isBirthday(cfg, l.year, l.month, l.day);
  } else {  // a quiet "needs setup" sign instead of a wrong time
    for (int k = grid::D1; k <= grid::D4; ++k) c.keys.add(static_cast<grid::Key>(k));
    if (!previewing) c.level = frame::levelFor(cfg.darkestPct);
  }
  if (test == Test::None || test == Test::Dcf) return c;
  const uint32_t elapsed = ms - testStartMs;
  if (elapsed > TEST_MAX_MS) {
    stopTest("ended by itself after 5 minutes");
  } else if (test == Test::Greeting) {
    c.birthday = true;
  } else if (test == Test::Current) {
    c.currentPhase = static_cast<int8_t>((elapsed / 10000) % 4);
    c.cap = false;
  } else if (test == Test::Words) {
    const uint32_t step = elapsed / 2000;
    if (step < grid::KEY_COUNT) {
      c.keys = words::KeySet();
      c.keys.add(static_cast<grid::Key>(step));
      c.birthday = false;
    } else if (step < grid::KEY_COUNT + 3u) {
      c.birthday = true;  // then the greeting for 6 s
    } else {
      stopTest("done");
    }
  }
  return c;
}

void updateBrightness(float dtSeconds) {
  const float targetPct = lightOk ? brightness::targetPct(lux, cfg) : brightness::fallbackPct(cfg);
  brightnessPct = easer.step(targetPct, dtSeconds);
}

void display(uint32_t ms) {
  const uint32_t interval = listening ? 1000 : (fading ? 20 : 50);
  if (ms - lastFrameMs < interval && !firstFrame) return;
  lastFrameMs = ms;
  const Content c = content(ms);
  if (firstFrame || c.keys != curKeys || c.birthday != curBirthday) {
    memcpy(fadeFrom, lastOut, sizeof(lastOut));
    curKeys = c.keys;
    curBirthday = c.birthday;
    fadeStartMs = ms;
    fading = !listening && !firstFrame;
    firstFrame = false;
  }
  if (c.currentPhase >= 0) {  // 10 LEDs at full red, green or blue, or all dark
    static const frame::Rgb phase[4] = {{255, 0, 0}, {0, 255, 0}, {0, 0, 255}, {0, 0, 0}};
    memset(out, 0, sizeof(out));
    for (int i = 0; i < 10 && i < grid::LED_COUNT; ++i) out[i] = phase[c.currentPhase];
    leds::show(out);
    memcpy(lastOut, out, sizeof(out));
    fading = false;
    return;
  }
  frame::render(c.keys, c.birthday, frame::warmWhite(cfg.warmth), c.level, target);
  if (fading) {
    const uint32_t p = ms - fadeStartMs;
    if (p >= FADE_MS) fading = false;
    frame::crossfade(fadeFrom, target, p >= FADE_MS ? 1000 : static_cast<uint16_t>(p), out, grid::LED_COUNT);
  } else {
    memcpy(out, target, sizeof(out));
  }
  if (c.cap) frame::scale(out, grid::LED_COUNT, frame::capFactor(out, grid::LED_COUNT, tuning::POWER, CAP_MA));
  leds::show(out);
  memcpy(lastOut, out, sizeof(out));
}

void dcfSchedule(uint32_t ms) {
  bool want;
#if defined(WORDCLOCK_DCF_INJECT)
  want = true;
#else
  if (test == Test::Dcf) {
    want = ms - testStartMs < DCF_TEST_MS;
    if (!want) stopTest("ended after 10 minutes");
  } else {
    want = planner.listen(
        schedule::DcfInputs{timeValid, nowUtc, store::lastSyncUtc(), ms / 1000, net::phoneOnAp(), net::homeUp()});
  }
#endif
  if (want == listening) return;
  listening = want;
  if (want) {
    net::radioOff();
    decoder.reset();
    uint32_t t;
    bool l;
    while (dcfpin::pop(t, l)) {
    }
    logEvent("DCF77: listening, WiFi off");
  } else {
    net::radioOn();
    web::restart();
    logEvent("DCF77: stopped listening, WiFi on");
  }
}

void dcfListen() {
  uint32_t t;
  bool level;
  while (dcfpin::pop(t, level)) {
    if (!listening || !decoder.onEdge(t, level)) continue;
    const int64_t utc = decoder.utc() + static_cast<int64_t>((millis() - decoder.markerMs()) / 1000);
    setTime(utc, store::Source::Dcf77);
    if (test == Test::Dcf) stopTest("time set");
  }
}

#if defined(WORDCLOCK_DCF_INJECT)
// Test build: a synthetic DCF77 signal on IO4 (jumper it to IO3) for German time now + 3 h 20 min.
void injectDcf(uint32_t ms) {
  const uint32_t elapsed = ms - injectStartMs;
  const uint32_t minute = elapsed / 60000, s = (elapsed / 1000) % 60, within = elapsed % 1000;
  if (minute != injectMinute) {
    injectMinute = minute;
    const int64_t next = injectBaseUtc + (static_cast<int64_t>(minute) + 1) * 60;  // the frame names the next minute
    const germantime::Local l = germantime::toLocal(next);
    const dcf77::Frame f{l.civil.year, l.civil.month, l.civil.day, l.civil.weekday, l.civil.hour, l.civil.minute,
                         l.cest, false};
    dcf77::encode(f, injectBits);
  }
  const bool pulse = s < 59 && within < (injectBits[s] ? 200u : 100u);
  digitalWrite(PIN_DCF_INJECT, pulse == INJECT_ACTIVE_HIGH ? HIGH : LOW);
}
#endif

void handleButton(uint32_t ms) {
  switch (button::poll(ms)) {
    case button::Action::Restart:
      logEvent("button: restart");
      delay(200);
      ESP.restart();
      break;
    case button::Action::FactoryReset:
      logEvent("button: factory reset");
      store::factoryReset();
      delay(200);
      ESP.restart();
      break;
    case button::Action::FactoryResetArmed:
      dotFlashWindow.start(ms, 2000);
      logEvent("button: release now for a factory reset");
      break;
    case button::Action::None:
      break;
  }
}

}  // namespace

String statusJson() {
  char buf[160];
  String j = "{";
  j += "\"version\":\"" WORDCLOCK_VERSION "\"";
  const germantime::Local l = germantime::toLocal(nowUtc);
  snprintf(buf, sizeof(buf), ",\"time\":\"%02d:%02d\",\"zone\":\"%s\",\"valid\":%s", l.civil.hour, l.civil.minute,
           l.cest ? "CEST" : "CET", timeValid ? "true" : "false");
  j += buf;
  const int64_t last = store::lastSyncUtc();
  snprintf(buf, sizeof(buf), ",\"source\":\"%s\",\"synced_ago_s\":%lld", sourceName(store::lastSyncSource()),
           last && timeValid ? static_cast<long long>(nowUtc - last) : -1LL);
  j += buf;
  j += ",\"home_ssid\":\"" + esc(net::homeSsid()) + "\",\"home_up\":" + (net::homeUp() ? "true" : "false") +
       ",\"home_ip\":\"" + net::homeIp() + "\"";
  snprintf(buf, sizeof(buf), ",\"lux\":%.0f,\"light_ok\":%s,\"brightness_pct\":%.0f", lux, lightOk ? "true" : "false",
           brightnessPct);
  j += buf;
  j += String(",\"auto_update\":") + (cfg.autoUpdate ? "true" : "false") + ",\"last_check\":\"" + esc(lastCheck) +
       "\",\"last_check_result\":\"" + esc(lastCheckResult) + "\"";
  snprintf(buf, sizeof(buf), ",\"boots\":%lu,\"reset_reason\":\"%s\"", static_cast<unsigned long>(store::bootCount()),
           resetText);
  j += buf;
  j += ",\"ap_password\":\"" + esc(store::apPassword()) + "\"";
  snprintf(buf, sizeof(buf),
           ",\"style\":\"%s\",\"sisch\":%s,\"warmth\":%d,\"brightest\":%d,\"darkest\":%d,\"bday_day\":%d,"
           "\"bday_month\":%d",
           cfg.style == words::Style::Mixed ? "mixed" : "traditional", cfg.sisch ? "true" : "false", cfg.warmth,
           cfg.brightestPct, cfg.darkestPct, cfg.birthdayDay, cfg.birthdayMonth);
  j += buf;
  j += String(",\"listening\":") + (listening ? "true" : "false") + ",\"test\":\"" + esc(testMode) + "\"}";
  return j;
}

settings::Settings currentSettings() { return cfg; }

void applySettings(const settings::Settings& s) {
  cfg = settings::sanitize(s);
  store::save(cfg);
  logEvent("settings saved");
}

void setTimeFromPhone(int64_t utc) { setTime(utc, store::Source::Phone); }

String checkUpdateNow() { return runUpdateCheck(); }

String startTest(const String& mode) {
  Test next;
  if (mode == "stop") {
    stopTest("stopped");
    return "stopped";
  } else if (mode == "words") {
    next = Test::Words;
  } else if (mode == "greeting") {
    next = Test::Greeting;
  } else if (mode == "current") {
    next = Test::Current;
  } else if (mode == "dcf") {
    next = Test::Dcf;
  } else {
    return "";
  }
  stopTest("stopped");
  test = next;
  testMode = mode;
  testStartMs = millis();
  logEvent("test %s started", mode.c_str());
  if (mode == "dcf") return "listening for DCF77; the WiFi is off for up to 10 minutes";
  return mode == "current" ? "current test: red, green, blue, dark, 10 s each, repeating"
                           : "test " + mode + " running";
}

void preview(float pct) {
  previewPct = constrain(pct, 0.0f, 100.0f);
  previewWindow.start(millis(), 10000);
}

String logText() {
  String out;
  for (int i = 0; i < events.size(); ++i) {
    const eventlog::Entry& e = events.at(i);
    char line[120];
    if (e.utc) {
      const germantime::Local l = germantime::toLocal(e.utc);
      snprintf(line, sizeof(line), "%02d.%02d. %02d:%02d:%02d  %s\n", l.civil.day, l.civil.month, l.civil.hour,
               l.civil.minute, l.civil.second, e.text);
    } else {
      snprintf(line, sizeof(line), "[%lu s]  %s\n", static_cast<unsigned long>(e.uptimeS), e.text);
    }
    out += line;
  }
  return out;
}

void logEvent(const char* fmt, ...) {
  char text[96];
  va_list ap;
  va_start(ap, fmt);
  vsnprintf(text, sizeof(text), fmt, ap);
  va_end(ap);
  events.add(millis() / 1000, timeValid ? nowUtc : 0, text);
  Serial.printf("[%lu] %s\n", millis() / 1000, text);
}

void begin() {
  pinMode(PIN_BOARD_LED, OUTPUT);
  digitalWrite(PIN_BOARD_LED, HIGH);  // blue LED off
  leds::begin();                      // dark at once
  Serial.begin(115200);
  Wire.begin(PIN_SDA, PIN_SCL);
  store::begin();
  cfg = store::load();
  const uint32_t boots = store::bumpBootCount();
  resetText = resetReason();
  logEvent("wordclock %s, boot %lu, reset: %s", WORDCLOCK_VERSION, static_cast<unsigned long>(boots), resetText);
  logEvent("setup WiFi \"%s\", password %s", AP_SSID, store::apPassword().c_str());
  if (!rtc::begin()) logEvent("DS3231 not found");
  lightOk = light::begin();
  if (!lightOk) logEvent("BH1750 not found");
  delay(200);  // the first measurement takes up to 180 ms
  if (lightOk) lightOk = light::read(lux);
  easer.reset(lightOk ? brightness::targetPct(lux, cfg) : brightness::fallbackPct(cfg));
  brightnessPct = easer.value();
  button::begin();
  readTime();
  logEvent(timeValid ? "time valid from DS3231" : "time not valid");
  updater::bootCheck();
  net::begin(store::apPassword());
  web::begin();
  // a hung loop restarts the clock (and rolls back a new version on trial); 60 s covers a download
  esp_task_wdt_config_t wdt = {60000, 0, true};
  esp_task_wdt_reconfigure(&wdt);
  enableLoopWDT();
#if defined(WORDCLOCK_CRASH_TEST)
  logEvent("CRASH TEST BUILD: crashes 30 s after start");
#endif
#if defined(WORDCLOCK_SOAK)
  logEvent("SOAK BUILD: fades through every word");
#endif
#if defined(WORDCLOCK_DEV_CAP)
  logEvent("development build: LEDs capped at 0.4 A");
#endif
  dcfpin::begin();
#if defined(WORDCLOCK_DCF_INJECT)
  pinMode(PIN_DCF_INJECT, OUTPUT);
  injectStartMs = millis();
  injectBaseUtc = ((timeValid ? nowUtc : 1814443200LL) + 3 * 3600 + 20 * 60) / 60 * 60;
  logEvent("DCF77 INJECTION BUILD: jumper IO4 to IO3");
#endif
}

void loop() {
  const uint32_t ms = millis();
  handleButton(ms);
  net::loop(ms);
  web::loop();
  if (ms - lastTimeReadMs >= 250) {
    lastTimeReadMs = ms;
    readTime();
  }
  if (ms - lastSecondMs >= 1000) {
    lastSecondMs = ms;
    float l;
    const bool ok = light::read(l);
    if (ok) lux = l;
    if (ok != lightOk) logEvent(ok ? "BH1750 answering" : "BH1750 not answering");
    lightOk = ok;
    updateBrightness(1.0f);
    internetTime();
    dcfSchedule(ms);
    dailyUpdate();
    updater::loop(ms / 1000);
  }
  dcfListen();
#if defined(WORDCLOCK_DCF_INJECT)
  injectDcf(ms);
#endif
  display(ms);
#if defined(WORDCLOCK_CRASH_TEST)
  if (ms > 30000) abort();
#endif
  if (ms - lastReportMs >= 10000) {
    lastReportMs = ms;
    report();
  }
}

}  // namespace app
