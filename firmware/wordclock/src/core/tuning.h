#pragma once
// Constants tuned on the real clock (see Task 16 of the firmware plan).

namespace tuning {

constexpr int MIN_DARKEST_PCT = 10;     // "darkest" can't go below this: the words stay readable
constexpr float LUX_DARK = 1.0f;        // at or below: darkest
constexpr float LUX_BRIGHT = 300.0f;    // at or above: brightest
constexpr float EASE_SECONDS = 15.0f;   // time constant of brightness changes
constexpr float DEAD_BAND_PCT = 2.0f;   // smaller differences are ignored

}  // namespace tuning
