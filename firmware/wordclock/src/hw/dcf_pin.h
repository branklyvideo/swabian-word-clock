#pragma once
// The DCF77 receiver's output on IO3: every change, time-stamped in an interrupt.
#include <stdint.h>

namespace dcfpin {

void begin();
bool pop(uint32_t& ms, bool& level);  // oldest change first

}  // namespace dcfpin
