#include "core/settings.h"
#include "doctest.h"

using settings::Settings;

TEST_CASE("sanitize clamps every field") {
  Settings s;
  s.darkestPct = 0;
  CHECK(settings::sanitize(s).darkestPct == 10);
  s = Settings();
  s.brightestPct = 120;
  CHECK(settings::sanitize(s).brightestPct == 100);
  s = Settings();
  s.brightestPct = 15;
  s.darkestPct = 25;
  CHECK(settings::sanitize(s).brightestPct == 25);
  s = Settings();
  s.warmth = 150;
  CHECK(settings::sanitize(s).warmth == 100);
  s = Settings();
  s.birthdayDay = 31;
  s.birthdayMonth = 2;
  Settings t = settings::sanitize(s);
  CHECK(t.birthdayDay == 0);
  CHECK(t.birthdayMonth == 0);
  s.birthdayDay = 29;
  t = settings::sanitize(s);
  CHECK(t.birthdayDay == 29);
  CHECK(t.birthdayMonth == 2);
  s = Settings();
  s.birthdayDay = 14;  // month missing
  CHECK(settings::sanitize(s).birthdayDay == 0);
  s = Settings();
  s.style = static_cast<words::Style>(7);
  CHECK(settings::sanitize(s).style == words::Style::Traditional);
}

TEST_CASE("birthday on its day, and 29 February on 28 February in other years") {
  Settings s;
  s.birthdayDay = 29;
  s.birthdayMonth = 2;
  CHECK(settings::isBirthday(s, 2028, 2, 29));
  CHECK(settings::isBirthday(s, 2027, 2, 28));
  CHECK_FALSE(settings::isBirthday(s, 2028, 2, 28));
  CHECK_FALSE(settings::isBirthday(s, 2027, 3, 1));
  s.birthdayDay = 14;
  s.birthdayMonth = 5;
  CHECK(settings::isBirthday(s, 2027, 5, 14));
  CHECK_FALSE(settings::isBirthday(s, 2027, 5, 15));
  Settings off;
  CHECK_FALSE(settings::isBirthday(off, 2027, 1, 1));
}
