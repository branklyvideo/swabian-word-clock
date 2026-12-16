#pragma once
// DS3231 real-time clock on I2C 0x68, holding UTC.
#include <stdint.h>

namespace rtc {

bool begin();                                // oscillator on battery, square wave off
bool read(int64_t& utc, bool& oscStopped);   // false if the chip doesn't answer or the data is invalid
bool write(int64_t utc);                     // also clears the oscillator-stop flag

}  // namespace rtc
