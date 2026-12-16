#pragma once
// Lit keys -> LED colours; crossfade; the current estimate and cap.
#include <stdint.h>

#include "leds_table.h"
#include "words.h"

namespace frame {

struct Rgb {
  uint8_t r, g, b;
};

// Current per channel at 255 (mA), and the base current with every LED dark (all LEDs' idle + board).
struct PowerModel {
  float mA_r, mA_g, mA_b, mA_base;
};

Rgb warmWhite(uint8_t warmth);  // 0 = tuning::WARMEST .. 100 = tuning::COOLEST
uint8_t levelFor(float pct);    // gamma 2.2; at least 1 when pct > 0

// out has grid::LED_COUNT entries. Each LED = colour x weight/255 x level/255. The message
// letters glow rose on the birthday; otherwise they're dark unless MSG is in keys.
void render(const words::KeySet& keys, bool birthday, Rgb white, uint8_t level, Rgb* out);
void crossfade(const Rgb* from, const Rgb* to, uint16_t perMille, Rgb* out, int n);

float estimateMilliamps(const Rgb* px, int n, const PowerModel& m);
float capFactor(const Rgb* px, int n, const PowerModel& m, float limit_mA);  // <= 1
void scale(Rgb* px, int n, float factor);                                     // rounds down

}  // namespace frame
