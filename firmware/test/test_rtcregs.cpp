#include "core/rtcregs.h"
#include "doctest.h"

TEST_CASE("DS3231 registers from UTC") {
  uint8_t r[7];
  rtcregs::encode(1798137000, r);  // Thu 2026-12-24 18:30:00 UTC
  const uint8_t expected[7] = {0x00, 0x30, 0x18, 0x04, 0x24, 0x12, 0x26};
  for (int i = 0; i < 7; ++i) CHECK(r[i] == expected[i]);
  int64_t t = 0;
  CHECK(rtcregs::decode(r, t));
  CHECK(t == 1798137000);
}

TEST_CASE("DS3231 decode rejects invalid BCD") {
  uint8_t r[7] = {0x00, 0x60, 0x18, 0x04, 0x24, 0x12, 0x26};
  int64_t t = 0;
  CHECK_FALSE(rtcregs::decode(r, t));
  uint8_t m[7] = {0x00, 0x30, 0x18, 0x04, 0x24, 0x13, 0x26};
  CHECK_FALSE(rtcregs::decode(m, t));
}

TEST_CASE("DS3231 decode ignores the century bit") {
  uint8_t r[7] = {0x00, 0x30, 0x18, 0x04, 0x24, 0x92, 0x26};
  int64_t t = 0;
  CHECK(rtcregs::decode(r, t));
  CHECK(t == 1798137000);
}
