#pragma once
// The setup WiFi password: 10 characters, no look-alikes (no i, l, o, 0, 1).
#include <stdint.h>

namespace password {

void make(uint32_t (*rng)(), char out[11]);

}  // namespace password
