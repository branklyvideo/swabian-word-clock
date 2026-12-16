#pragma once
// Constants tuned on the real clock (see Task 16 of the firmware plan).
#include "frame.h"

namespace tuning {

constexpr int MIN_DARKEST_PCT = 10;     // "darkest" can't go below this: the words stay readable
constexpr float LUX_DARK = 1.0f;        // at or below: darkest
constexpr float LUX_BRIGHT = 300.0f;    // at or above: brightest
constexpr float EASE_SECONDS = 15.0f;   // time constant of brightness changes
constexpr float DEAD_BAND_PCT = 2.0f;   // smaller differences are ignored

// Colours at full level (placeholders until tuned on the clock).
constexpr frame::Rgb WARMEST = {255, 147, 44};
constexpr frame::Rgb COOLEST = {255, 209, 163};
constexpr frame::Rgb ROSE = {255, 40, 90};

// mA per channel at 255 (r, g, b) and with every LED dark: conservative until measured.
constexpr frame::PowerModel POWER = {20.0f, 20.0f, 20.0f, 400.0f};

// Current caps (mA): the normal build, and the development build for USB power from a PC.
constexpr float CAP_MA = 2500.0f;
constexpr float DEV_CAP_MA = POWER.mA_base + 400.0f;  // "LEDs at 0.4 A" on top of the dark base

}  // namespace tuning
