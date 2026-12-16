#include "frame.h"

#include <math.h>

#include "tuning.h"

namespace frame {
namespace {

uint8_t mix(uint8_t a, uint8_t b, int num, int den) {
  return static_cast<uint8_t>((a * (den - num) + b * num + den / 2) / den);
}

Rgb scaled(Rgb c, uint8_t weight, uint8_t level) {
  auto f = [&](uint8_t v) { return static_cast<uint8_t>((v * weight * level + 32512) / 65025); };
  return Rgb{f(c.r), f(c.g), f(c.b)};
}

}  // namespace

Rgb warmWhite(uint8_t warmth) {
  const int w = warmth > 100 ? 100 : warmth;
  return Rgb{mix(tuning::WARMEST.r, tuning::COOLEST.r, w, 100), mix(tuning::WARMEST.g, tuning::COOLEST.g, w, 100),
             mix(tuning::WARMEST.b, tuning::COOLEST.b, w, 100)};
}

uint8_t levelFor(float pct) {
  if (!(pct > 0)) return 0;
  if (pct >= 100) return 255;
  const long v = lroundf(255.0f * powf(pct / 100.0f, 2.2f));
  return static_cast<uint8_t>(v < 1 ? 1 : v);
}

void render(const words::KeySet& keys, bool birthday, Rgb white, uint8_t level, Rgb* out) {
  for (int i = 0; i < grid::LED_COUNT; ++i) out[i] = Rgb{0, 0, 0};
  for (int k = 0; k < grid::KEY_COUNT; ++k) {
    const bool rose = k == grid::MSG && birthday;
    if (!rose && !keys.has(static_cast<grid::Key>(k))) continue;
    const Rgb colour = rose ? tuning::ROSE : white;
    for (int i = grid::KEY_FIRST[k]; i < grid::KEY_FIRST[k + 1]; ++i)
      out[grid::KEY_LEDS[i].index] = scaled(colour, grid::KEY_LEDS[i].weight, level);
  }
}

void crossfade(const Rgb* from, const Rgb* to, uint16_t perMille, Rgb* out, int n) {
  const int p = perMille > 1000 ? 1000 : perMille;
  for (int i = 0; i < n; ++i)
    out[i] = Rgb{mix(from[i].r, to[i].r, p, 1000), mix(from[i].g, to[i].g, p, 1000), mix(from[i].b, to[i].b, p, 1000)};
}

float estimateMilliamps(const Rgb* px, int n, const PowerModel& m) {
  float sum = 0;
  for (int i = 0; i < n; ++i) sum += px[i].r * m.mA_r + px[i].g * m.mA_g + px[i].b * m.mA_b;
  return m.mA_base + sum / 255.0f;
}

float capFactor(const Rgb* px, int n, const PowerModel& m, float limit_mA) {
  const float total = estimateMilliamps(px, n, m);
  if (total <= limit_mA) return 1.0f;
  const float channels = total - m.mA_base;
  const float room = limit_mA - m.mA_base;
  return room <= 0 ? 0.0f : room / channels;
}

void scale(Rgb* px, int n, float factor) {
  if (factor >= 1.0f) return;
  const float f = factor < 0 ? 0 : factor;
  for (int i = 0; i < n; ++i)
    px[i] = Rgb{static_cast<uint8_t>(px[i].r * f), static_cast<uint8_t>(px[i].g * f), static_cast<uint8_t>(px[i].b * f)};
}

}  // namespace frame
