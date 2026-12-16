#pragma once
// The setup button on IO10 (to GND). Hold 3 s: restart. Hold 10 s: factory reset.
#include <stdint.h>

namespace button {

enum class Action { None, Restart, FactoryReset, FactoryResetArmed };

void begin();
Action poll(uint32_t nowMs);  // FactoryResetArmed once when 10 s is reached; the others on release

}  // namespace button
