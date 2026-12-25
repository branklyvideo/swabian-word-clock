#include "hwtest.h"

#include <Arduino.h>
#include <Wire.h>

#include "../core/germantime.h"
#include "../core/testpattern.h"
#include "../core/tuning.h"
#include "../hw/dcf_pin.h"
#include "../hw/leds.h"
#include "../hw/light_bh1750.h"
#include "../hw/rtc_ds3231.h"
#include "config.h"
#include "version_info.h"

namespace hwtest {
namespace {

using testpattern::Phase;

frame::Rgb px[grid::LED_COUNT];
uint32_t startMs = 0, skipMs = 0, lastFrameMs = 0, lastReportMs = 0, buttonChangeMs = 0, dcfChanges = 0;
int lastPhase = -1, lastRow = -2, reports = 0;
bool buttonDown = false;

const char* i2cName(uint8_t a) {
  switch (a) {
    case 0x68: return "DS3231 clock";
    case 0x57: return "EEPROM on the clock module";
    case 0x23: return "BH1750 light sensor";
    case 0x5C: return "BH1750 light sensor (ADDR high)";
    default: return "unknown";
  }
}

void scan() {
  Serial.print("I2C:");
  int found = 0;
  for (uint8_t a = 1; a < 127; ++a) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.printf(" 0x%02X %s;", a, i2cName(a));
      ++found;
    }
  }
  Serial.println(found ? "" : " nothing found: check SDA, SCL and the 3.3 V to J5 and J6");
}

void report() {
  int64_t utc = 0;
  bool stopped = false;
  if (rtc::read(utc, stopped)) {
    const germantime::Civil c = germantime::civilFromUnix(utc);
    Serial.printf("DS3231: %04d-%02d-%02d %02d:%02d:%02d UTC%s\n", c.year, c.month, c.day, c.hour, c.minute, c.second,
                  stopped ? " (not set yet: normal for a new module)" : "");
  } else {
    Serial.println("DS3231: not answering (J6)");
  }
  float lux = 0;
  if (light::read(lux)) Serial.printf("BH1750: %.0f lux (cover the sensor: it should drop)\n", lux);
  else Serial.println("BH1750: not answering (J5)");
  Serial.printf("DCF77: pin %s, %lu changes in 2 s%s\n", digitalRead(PIN_DCF) ? "high" : "low",
                static_cast<unsigned long>(dcfChanges), dcfChanges ? "" : " (no signal: normal outside Germany)");
  dcfChanges = 0;
  if (++reports % 5 == 0) scan();
}

void button(uint32_t ms) {
  const bool down = digitalRead(PIN_BUTTON) == LOW;
  if (down == buttonDown || ms - buttonChangeMs < 30) return;
  buttonChangeMs = ms;
  buttonDown = down;
  if (!down) {
    Serial.println("button: released");
    return;
  }
  uint32_t in = 0;
  const Phase p = testpattern::phaseAt(ms - startMs + skipMs, in);
  skipMs += testpattern::durationMs(p) - in;  // jump to the start of the next pattern
  Serial.println("button: pressed, next pattern");
}

void frameOut(uint32_t ms) {
  if (ms - lastFrameMs < 20) return;
  lastFrameMs = ms;
  uint32_t in = 0;
  const Phase p = testpattern::phaseAt(ms - startMs + skipMs, in);
  if (static_cast<int>(p) != lastPhase) {
    lastPhase = static_cast<int>(p);
    lastRow = -2;
    Serial.printf("LEDs: %s\n", testpattern::name(p));
  }
  if (p == Phase::Walk) {
    const int r = testpattern::rowOf(testpattern::walkIndex(in));
    if (r != lastRow) {
      lastRow = r;
      if (r >= 0) Serial.printf("  walk: row %d, LEDs %d to %d\n", r + 1, grid::ROW_FIRST[r] + 1, grid::ROW_FIRST[r + 1]);
      else Serial.println("  walk: corner dots D4, D3, D2, D1");
    }
  }
  testpattern::render(p, in, px);
  // always the development cap, so the test also runs from a PC's USB port
  frame::scale(px, grid::LED_COUNT, frame::capFactor(px, grid::LED_COUNT, tuning::POWER, tuning::DEV_CAP_MA));
  leds::show(px);
}

}  // namespace

void begin() {
  pinMode(PIN_BOARD_LED, OUTPUT);
  digitalWrite(PIN_BOARD_LED, HIGH);
  leds::begin();
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  Serial.begin(115200);
  delay(1500);  // time to open the serial monitor
  Wire.begin(PIN_SDA, PIN_SCL);
  rtc::begin();
  light::begin();
  dcfpin::begin();
  Serial.printf("\nwordclock %s HARDWARE TEST, %d LEDs\n", WORDCLOCK_VERSION, grid::LED_COUNT);
  Serial.println("LED patterns repeat: walk, rows, all white, words, corner dots. Press the button to skip ahead.");
  scan();
  startMs = millis();
}

void loop() {
  const uint32_t ms = millis();
  button(ms);
  uint32_t t;
  bool level;
  while (dcfpin::pop(t, level)) ++dcfChanges;
  frameOut(ms);
  if (ms - lastReportMs >= 2000) {
    lastReportMs = ms;
    report();
  }
}

}  // namespace hwtest
