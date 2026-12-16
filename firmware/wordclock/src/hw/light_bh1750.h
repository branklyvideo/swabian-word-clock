#pragma once
// BH1750 light sensor on I2C 0x23, continuous high-resolution mode.

namespace light {

bool begin();
bool read(float& lux);

}  // namespace light
