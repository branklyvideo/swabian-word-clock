#include "core/germantime.h"
#include "core/schedule.h"
#include "doctest.h"

using schedule::DcfInputs;
using schedule::DcfPlanner;

// UTC of a German local time on 2027-07-01 (CEST) or any given date.
static int64_t at(int y, int mo, int d, int h, int mi, int s = 0) {
  const int64_t guess = germantime::unixFromCivil(germantime::Civil{y, mo, d, h, mi, s, 0});
  for (int64_t off : {7200, 3600}) {
    const auto l = germantime::toLocal(guess - off);
    if (l.civil.hour == h && l.civil.minute == mi && l.civil.second == s) return guess - off;
  }
  return guess - 3600;
}

static DcfInputs valid(int64_t now, int64_t lastSync, uint32_t uptime, bool phone = false) {
  return DcfInputs{true, now, lastSync, uptime, phone};
}

TEST_CASE("internet time: at once, every 6 hours, retry after 30 minutes") {
  CHECK(schedule::ntpDue(5, false, 0, false));
  CHECK_FALSE(schedule::ntpDue(1000 + 600, true, 1000, false));
  CHECK(schedule::ntpDue(1000 + 1860, true, 1000, false));
  CHECK_FALSE(schedule::ntpDue(1000 + 5 * 3600, true, 1000, true));
  CHECK(schedule::ntpDue(1000 + 6 * 3600, true, 1000, true));
}

TEST_CASE("DCF77 stays off while the last sync is recent") {
  DcfPlanner p;
  const int64_t now = at(2027, 7, 1, 2, 30);
  CHECK_FALSE(p.listen(valid(now, now - 3600, 100)));
}

TEST_CASE("DCF77 night window 02:00 to 04:00 when the last sync is old") {
  DcfPlanner p;
  const int64_t now = at(2027, 7, 1, 2, 30);
  CHECK(p.listen(valid(now, now - 25 * 3600, 100)));
  DcfPlanner q;
  CHECK_FALSE(q.listen(valid(at(2027, 7, 1, 1, 59), now - 25 * 3600, 100)));
  DcfPlanner r;
  CHECK_FALSE(r.listen(valid(at(2027, 7, 1, 4, 0), now - 25 * 3600, 100)));
}

TEST_CASE("a phone on the setup WiFi blocks the night window") {
  DcfPlanner p;
  const int64_t now = at(2027, 7, 1, 2, 30);
  CHECK_FALSE(p.listen(valid(now, now - 25 * 3600, 100, true)));
}

TEST_CASE("the 11:00 day window listens for 600 seconds") {
  DcfPlanner p;
  const int64_t start = at(2027, 7, 1, 11, 0), stale = start - 30 * 3600;
  int on = 0;
  for (int s = 0; s < 600; ++s) on += p.listen(valid(start + s, stale, 5000 + s));
  CHECK(on == 600);
  CHECK_FALSE(p.listen(valid(start + 600, stale, 5600)));
}

TEST_CASE("a day window blocked by a phone runs its 600 seconds once the phone leaves") {
  DcfPlanner p;
  const int64_t start = at(2027, 7, 1, 11, 0), stale = start - 30 * 3600;
  for (int s = 0; s < 300; ++s) CHECK_FALSE(p.listen(valid(start + s, stale, 5000 + s, true)));
  int on = 0;
  for (int s = 300; s < 900; ++s) on += p.listen(valid(start + s, stale, 5000 + s));
  CHECK(on == 600);
  CHECK_FALSE(p.listen(valid(start + 900, stale, 5900)));
}

TEST_CASE("without a valid time: 20 minutes WiFi first, then 10 minutes listening") {
  DcfPlanner p;
  CHECK_FALSE(p.listen(DcfInputs{false, 0, 0, 1, false, false}));    // the setup WiFi is up after boot
  CHECK_FALSE(p.listen(DcfInputs{false, 0, 0, 1199, false, false}));
  CHECK(p.listen(DcfInputs{false, 0, 0, 1200, false, false}));
  CHECK(p.listen(DcfInputs{false, 0, 0, 1799, false, false}));
  CHECK_FALSE(p.listen(DcfInputs{false, 0, 0, 1800, false, false}));
  CHECK_FALSE(p.listen(DcfInputs{false, 0, 0, 1300, true, false}));  // a phone on the setup WiFi
}

TEST_CASE("without a valid time but with the home WiFi up, internet time comes first") {
  DcfPlanner p;
  CHECK_FALSE(p.listen(DcfInputs{false, 0, 0, 1300, false, true}));
}

TEST_CASE("the night window works on the spring-forward night") {
  DcfPlanner p;
  const int64_t now = at(2027, 3, 28, 3, 30);
  CHECK(germantime::toLocal(now).cest);
  CHECK(p.listen(valid(now, now - 30 * 3600, 100)));
}

TEST_CASE("daily update check between 13:00 and 17:00") {
  for (uint32_t r = 0; r < 1000; ++r) {
    const int m = schedule::updateMinute(r * 2654435761u);
    CHECK(m >= 780);
    CHECK(m < 1020);
  }
  CHECK(schedule::updateDue(20270101, 900, 20261231, 899));
  CHECK_FALSE(schedule::updateDue(20270101, 900, 20270101, 899));
  CHECK_FALSE(schedule::updateDue(20270101, 898, 20261231, 899));
}
