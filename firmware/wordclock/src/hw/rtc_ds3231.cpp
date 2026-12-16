#include "rtc_ds3231.h"

#include <Wire.h>

#include "../core/rtcregs.h"

namespace rtc {
namespace {

constexpr uint8_t ADDR = 0x68;
constexpr uint8_t REG_CONTROL = 0x0E, REG_STATUS = 0x0F;

bool writeReg(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission() == 0;
}

bool readRegs(uint8_t reg, uint8_t* out, int n) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(ADDR, static_cast<uint8_t>(n)) != n) return false;
  for (int i = 0; i < n; ++i) out[i] = Wire.read();
  return true;
}

}  // namespace

bool begin() { return writeReg(REG_CONTROL, 0x1C); }  // EOSC=0, INTCN=1, alarms off

bool read(int64_t& utc, bool& oscStopped) {
  uint8_t regs[7], status;
  if (!readRegs(0x00, regs, 7) || !readRegs(REG_STATUS, &status, 1)) return false;
  oscStopped = status & 0x80;
  return rtcregs::decode(regs, utc);
}

bool write(int64_t utc) {
  uint8_t regs[7], status = 0;
  rtcregs::encode(utc, regs);
  Wire.beginTransmission(ADDR);
  Wire.write(0x00);
  Wire.write(regs, 7);
  if (Wire.endTransmission() != 0) return false;
  if (!readRegs(REG_STATUS, &status, 1)) return false;
  return writeReg(REG_STATUS, status & 0x7F);
}

}  // namespace rtc
