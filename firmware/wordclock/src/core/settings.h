#pragma once
// The clock's settings, as stored in flash and edited on the setup page.
#include <stdint.h>

#include "words.h"

namespace settings {

struct Settings {
  words::Style style = words::Style::Traditional;
  bool sisch = true;
  uint8_t warmth = 30;  // 0 = warmest .. 100 = coolest
  uint8_t brightestPct = 90;
  uint8_t darkestPct = 25;
  uint8_t birthdayDay = 0, birthdayMonth = 0;  // 0/0 = off
  bool autoUpdate = true;
};

Settings sanitize(Settings s);
// 29 February lights on 28 February in years without one.
bool isBirthday(const Settings& s, int year, int month, int day);

}  // namespace settings
