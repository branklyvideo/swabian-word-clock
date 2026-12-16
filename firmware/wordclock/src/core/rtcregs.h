#pragma once
// DS3231 time registers 0x00-0x06 <-> Unix seconds UTC (BCD, 24-hour mode, years 2000-2099).
#include <stdint.h>

namespace rtcregs {

void encode(int64_t utc, uint8_t regs[7]);           // weekday register = ISO weekday, century bit 0
bool decode(const uint8_t regs[7], int64_t& utc);    // false on invalid BCD or out-of-range fields

}  // namespace rtcregs
