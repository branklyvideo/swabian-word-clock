#include "core/germantime.h"
#include "doctest.h"

using namespace germantime;

static void checkCivil(const Civil& c, int y, int mo, int d, int h, int mi, int s) {
  CHECK(c.year == y);
  CHECK(c.month == mo);
  CHECK(c.day == d);
  CHECK(c.hour == h);
  CHECK(c.minute == mi);
  CHECK(c.second == s);
}

TEST_CASE("summer time starts and ends at 01:00 UTC on the last Sundays of March and October") {
  CHECK_FALSE(isSummerTime(1774745999));  // 2026-03-29
  CHECK(isSummerTime(1774746000));
  CHECK(isSummerTime(1792889999));        // 2026-10-25
  CHECK_FALSE(isSummerTime(1792890000));
  CHECK_FALSE(isSummerTime(1806195599));  // 2027-03-28
  CHECK(isSummerTime(1806195600));
  CHECK(isSummerTime(1824944399));        // 2027-10-31
  CHECK_FALSE(isSummerTime(1824944400));
  CHECK(isSummerTime(1901149200));        // 2030-03-31
  CHECK_FALSE(isSummerTime(1919293200));  // 2030-10-27
}

TEST_CASE("local time across the spring change") {
  Local a = toLocal(1806195599);
  checkCivil(a.civil, 2027, 3, 28, 1, 59, 59);
  CHECK_FALSE(a.cest);
  Local b = toLocal(1806195600);
  checkCivil(b.civil, 2027, 3, 28, 3, 0, 0);
  CHECK(b.cest);
}

TEST_CASE("local time across the autumn change") {
  Local a = toLocal(1824944399);
  checkCivil(a.civil, 2027, 10, 31, 2, 59, 59);
  CHECK(a.cest);
  Local b = toLocal(1824944400);
  checkCivil(b.civil, 2027, 10, 31, 2, 0, 0);
  CHECK_FALSE(b.cest);
}

TEST_CASE("local to UTC") {
  CHECK(localToUtc(Civil{2027, 3, 28, 3, 0, 0, 0}, true) == 1806195600);
  CHECK(localToUtc(Civil{2026, 12, 24, 19, 30, 0, 0}, false) == 1798137000);
}

TEST_CASE("civil dates round-trip and weekdays") {
  for (int64_t t = 1767225600; t < 2208988800; t += 86400 * 7 + 3601)  // 2026..2040
    CHECK(unixFromCivil(civilFromUnix(t)) == t);
  CHECK(civilFromUnix(1806195600).weekday == 7);  // Sunday
  CHECK(civilFromUnix(1798137000).weekday == 4);  // Thursday 2026-12-24
}
