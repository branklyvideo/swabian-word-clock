#include "core/timekeeper.h"
#include "doctest.h"

constexpr int64_t T = 1798137000;  // 2026-12-24 18:30 UTC

TEST_CASE("a good DS3231 read at boot makes the time valid and sets the system clock") {
  timekeeper::Keeper k;
  k.onRtcRead(true, T, false, 0);
  CHECK(k.valid());
  CHECK(k.now() == T);
  int64_t set = 0;
  CHECK(k.systemNeedsSet(set));
  CHECK(set == T);
  CHECK_FALSE(k.systemNeedsSet(set));  // once
}

TEST_CASE("a single failed DS3231 read keeps the time valid, from the system clock") {
  timekeeper::Keeper k;
  k.onRtcRead(true, T, false, 0);
  int64_t set;
  k.systemNeedsSet(set);
  k.onRtcRead(false, 0, false, T + 1);
  CHECK(k.valid());
  CHECK(k.now() == T + 1);
  CHECK(k.rtcAnswering());
}

TEST_CASE("the DS3231 counts as not answering only after 3 failed reads in a row") {
  timekeeper::Keeper k;
  k.onRtcRead(true, T, false, 0);
  k.onRtcRead(false, 0, false, T);
  k.onRtcRead(false, 0, false, T);
  CHECK(k.rtcAnswering());
  k.onRtcRead(false, 0, false, T);
  CHECK_FALSE(k.rtcAnswering());
  k.onRtcRead(true, T + 2, false, T + 2);
  CHECK(k.rtcAnswering());
}

TEST_CASE("a stopped oscillator means no valid time until a sync") {
  timekeeper::Keeper k;
  k.onRtcRead(true, 946684800, true, 0);  // 2000-01-01 after a dead battery
  CHECK_FALSE(k.valid());
  k.onSync(T);
  k.onRtcRead(true, T, false, T);
  CHECK(k.valid());
}

TEST_CASE("a year before 2026 is not a valid time") {
  timekeeper::Keeper k;
  k.onRtcRead(true, 1700000000, false, 0);  // 2023
  CHECK_FALSE(k.valid());
}

TEST_CASE("without a DS3231, the time is valid only after a sync") {
  timekeeper::Keeper k;
  k.onRtcRead(false, 0, false, 0);
  CHECK_FALSE(k.valid());
  k.onSync(T);
  k.onRtcRead(false, 0, false, T + 5);
  CHECK(k.valid());
  CHECK(k.now() == T + 5);
}

TEST_CASE("the system clock is corrected when it drifts more than 2 s from the DS3231") {
  timekeeper::Keeper k;
  int64_t set;
  k.onRtcRead(true, T, false, T);
  CHECK_FALSE(k.systemNeedsSet(set));
  k.onRtcRead(true, T + 100, false, T + 103);
  CHECK(k.systemNeedsSet(set));
  CHECK(set == T + 100);
}
