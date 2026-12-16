#include "light_bh1750.h"

#include <Wire.h>

namespace light {
namespace {

constexpr uint8_t ADDR = 0x23;

bool command(uint8_t c) {
  Wire.beginTransmission(ADDR);
  Wire.write(c);
  return Wire.endTransmission() == 0;
}

}  // namespace

bool begin() { return command(0x01) && command(0x10); }  // power on, continuous H-resolution

bool read(float& lux) {
  if (Wire.requestFrom(ADDR, static_cast<uint8_t>(2)) != 2) {
    begin();  // the sensor may have been reconnected
    return false;
  }
  const uint16_t raw = static_cast<uint16_t>(Wire.read() << 8 | Wire.read());
  lux = raw / 1.2f;
  return true;
}

}  // namespace light
