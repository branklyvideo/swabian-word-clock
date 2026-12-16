#pragma once
// The LED chain. Only leds.cpp knows which library drives it (chosen by the soak test).
#include "../core/frame.h"

namespace leds {

bool begin();
void show(const frame::Rgb* px);  // grid::LED_COUNT pixels

}  // namespace leds
