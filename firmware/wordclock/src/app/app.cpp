#include "app.h"

#include <Wire.h>
#include <esp_system.h>
#include <stdarg.h>
#include <sys/time.h>

#include "../core/eventlog.h"
#include "../core/germantime.h"
#include "../hw/button.h"
#include "../hw/light_bh1750.h"
#include "../hw/rtc_ds3231.h"
#include "../hw/store.h"
#include "config.h"
#include "version_info.h"

namespace app {
namespace {

eventlog::Log events;
settings::Settings cfg;

// time
bool rtcOk = false;
bool timeValid = false;
bool systemTimeSet = false;  // set by a sync, used when the DS3231 doesn't answer
int64_t nowUtc = 0;
uint32_t lastTimeReadMs = 0;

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

void readTime() {
  int64_t utc = 0;
  bool stopped = false;
  if (rtc::read(utc, stopped)) {
    if (!rtcOk) logEvent("DS3231 found");
    rtcOk = true;
    nowUtc = utc;
    timeValid = !stopped && germantime::civilFromUnix(utc).year >= 2026;
    return;
  }
  if (rtcOk) logEvent("DS3231 not answering: using the system clock");
  rtcOk = false;
  nowUtc = time(nullptr);
  timeValid = systemTimeSet;
}

void setTime(int64_t utc, store::Source source) {
  timeval tv{static_cast<time_t>(utc), 0};
  settimeofday(&tv, nullptr);
  systemTimeSet = true;
  const bool written = rtc::write(utc);
  store::setLastSync(utc, source);
  static const char* names[] = {"none", "rtc", "internet", "dcf77", "phone"};
  logEvent("time set by %s%s", names[static_cast<int>(source)], written ? "" : " (DS3231 write failed)");
  readTime();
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
      logEvent("button: release now for a factory reset");
      break;
    case button::Action::None:
      break;
  }
}

}  // namespace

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
  Serial.begin(115200);
  Wire.begin(PIN_SDA, PIN_SCL);
  store::begin();
  cfg = store::load();
  const uint32_t boots = store::bumpBootCount();
  logEvent("wordclock %s, boot %lu, reset: %s", WORDCLOCK_VERSION, static_cast<unsigned long>(boots), resetReason());
  logEvent("setup WiFi \"%s\", password %s", AP_SSID, store::apPassword().c_str());
  rtcOk = rtc::begin();
  if (!rtcOk) logEvent("DS3231 not found");
  lightOk = light::begin();
  if (!lightOk) logEvent("BH1750 not found");
  button::begin();
  readTime();
  logEvent(timeValid ? "time valid from DS3231" : "time not valid");
}

void loop() {
  const uint32_t ms = millis();
  handleButton(ms);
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
  }
  if (ms - lastReportMs >= 10000) {
    lastReportMs = ms;
    report();
  }
}

}  // namespace app
