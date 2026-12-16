#include "settings.h"

#include "tuning.h"

namespace settings {
namespace {

bool leapYear(int y) { return (y % 4 == 0 && y % 100 != 0) || y % 400 == 0; }

int maxDay(int month) {
  static const int days[12] = {31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
  return days[month - 1];
}

}  // namespace

Settings sanitize(Settings s) {
  if (s.style != words::Style::Traditional && s.style != words::Style::Mixed) s.style = words::Style::Traditional;
  if (s.warmth > 100) s.warmth = 100;
  if (s.darkestPct < tuning::MIN_DARKEST_PCT) s.darkestPct = tuning::MIN_DARKEST_PCT;
  if (s.darkestPct > 100) s.darkestPct = 100;
  if (s.brightestPct > 100) s.brightestPct = 100;
  if (s.brightestPct < s.darkestPct) s.brightestPct = s.darkestPct;
  const bool valid = s.birthdayMonth >= 1 && s.birthdayMonth <= 12 && s.birthdayDay >= 1 &&
                     s.birthdayDay <= maxDay(s.birthdayMonth);
  if (!valid) s.birthdayDay = s.birthdayMonth = 0;
  return s;
}

bool isBirthday(const Settings& s, int year, int month, int day) {
  if (s.birthdayDay == 0 || s.birthdayMonth == 0) return false;
  if (s.birthdayMonth == 2 && s.birthdayDay == 29 && !leapYear(year)) return month == 2 && day == 28;
  return month == s.birthdayMonth && day == s.birthdayDay;
}

}  // namespace settings
