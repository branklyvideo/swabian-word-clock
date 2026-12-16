#include "rtcregs.h"

#include "germantime.h"

namespace rtcregs {
namespace {

uint8_t toBcd(int v) { return static_cast<uint8_t>((v / 10) << 4 | (v % 10)); }

bool fromBcd(uint8_t b, int lo, int hi, int& out) {
  if ((b & 0x0F) > 9 || (b >> 4) > 9) return false;
  out = (b >> 4) * 10 + (b & 0x0F);
  return out >= lo && out <= hi;
}

}  // namespace

void encode(int64_t utc, uint8_t regs[7]) {
  const germantime::Civil c = germantime::civilFromUnix(utc);
  regs[0] = toBcd(c.second);
  regs[1] = toBcd(c.minute);
  regs[2] = toBcd(c.hour);  // bit 6 clear: 24-hour mode
  regs[3] = static_cast<uint8_t>(c.weekday);
  regs[4] = toBcd(c.day);
  regs[5] = toBcd(c.month);
  regs[6] = toBcd(c.year % 100);
}

bool decode(const uint8_t regs[7], int64_t& utc) {
  germantime::Civil c{};
  int yy = 0;
  if (!fromBcd(regs[0] & 0x7F, 0, 59, c.second) || !fromBcd(regs[1] & 0x7F, 0, 59, c.minute) ||
      (regs[2] & 0x40) || !fromBcd(regs[2] & 0x3F, 0, 23, c.hour) ||
      !fromBcd(regs[4] & 0x3F, 1, 31, c.day) || !fromBcd(regs[5] & 0x1F, 1, 12, c.month) ||
      !fromBcd(regs[6], 0, 99, yy))
    return false;
  c.year = 2000 + yy;
  utc = germantime::unixFromCivil(c);
  return true;
}

}  // namespace rtcregs
