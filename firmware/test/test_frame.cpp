#include <vector>

#include "core/frame.h"
#include "core/leds_table.h"
#include "core/tuning.h"
#include "doctest.h"

using frame::Rgb;

static uint8_t scaled(uint8_t c, uint8_t weight, uint8_t level) {
  return static_cast<uint8_t>((c * weight * level + 32512) / 65025);
}

static bool isKeyLed(grid::Key k, uint16_t index) {
  for (int i = grid::KEY_FIRST[k]; i < grid::KEY_FIRST[k + 1]; ++i)
    if (grid::KEY_LEDS[i].index == index) return true;
  return false;
}

TEST_CASE("render lights only the key's LEDs, scaled by their weights") {
  words::KeySet keys;
  keys.add(grid::SISCH);
  std::vector<Rgb> out(grid::LED_COUNT);
  frame::render(keys, false, frame::warmWhite(0), 255, out.data());
  for (int i = grid::KEY_FIRST[grid::SISCH]; i < grid::KEY_FIRST[grid::SISCH + 1]; ++i) {
    const grid::LedRef& l = grid::KEY_LEDS[i];
    CHECK(out[l.index].r == scaled(tuning::WARMEST.r, l.weight, 255));
    CHECK(out[l.index].g == scaled(tuning::WARMEST.g, l.weight, 255));
    CHECK(out[l.index].b == scaled(tuning::WARMEST.b, l.weight, 255));
  }
  for (uint16_t i = 0; i < grid::LED_COUNT; ++i)
    if (!isKeyLed(grid::SISCH, i)) CHECK((out[i].r | out[i].g | out[i].b) == 0);
}

TEST_CASE("the birthday lights the 13 message LEDs in rose") {
  std::vector<Rgb> out(grid::LED_COUNT);
  frame::render(words::KeySet(), true, frame::warmWhite(0), 255, out.data());
  int lit = 0;
  for (int i = grid::KEY_FIRST[grid::MSG]; i < grid::KEY_FIRST[grid::MSG + 1]; ++i) {
    const Rgb& p = out[grid::KEY_LEDS[i].index];
    CHECK(p.r == tuning::ROSE.r);
    CHECK(p.g == tuning::ROSE.g);
    CHECK(p.b == tuning::ROSE.b);
    ++lit;
  }
  CHECK(lit == 13);
}

TEST_CASE("warm white blends from warmest to coolest") {
  CHECK(frame::warmWhite(0).b == tuning::WARMEST.b);
  CHECK(frame::warmWhite(100).b == tuning::COOLEST.b);
  CHECK(frame::warmWhite(50).g > tuning::WARMEST.g);
}

TEST_CASE("crossfade") {
  const Rgb from[1] = {{0, 100, 200}}, to[1] = {{200, 100, 0}};
  Rgb out[1];
  frame::crossfade(from, to, 0, out, 1);
  CHECK(out[0].r == 0);
  frame::crossfade(from, to, 1000, out, 1);
  CHECK(out[0].r == 200);
  CHECK(out[0].b == 0);
  frame::crossfade(from, to, 500, out, 1);
  CHECK(out[0].r == doctest::Approx(100).epsilon(0.011));
  CHECK(out[0].g == 100);
}

TEST_CASE("current estimate") {
  std::vector<Rgb> px(grid::LED_COUNT, Rgb{0, 0, 0});
  CHECK(frame::estimateMilliamps(px.data(), grid::LED_COUNT, tuning::POWER) == doctest::Approx(tuning::POWER.mA_base));
  px[0] = Rgb{255, 0, 0};
  CHECK(frame::estimateMilliamps(px.data(), grid::LED_COUNT, tuning::POWER) ==
        doctest::Approx(tuning::POWER.mA_base + tuning::POWER.mA_r));
}

TEST_CASE("the cap brings every used LED at full white down to 2500 mA") {
  std::vector<Rgb> px(grid::LED_COUNT, Rgb{0, 0, 0});
  for (int i = 0; i < grid::KEY_FIRST[grid::KEY_COUNT]; ++i) px[grid::KEY_LEDS[i].index] = Rgb{255, 255, 255};
  const float f = frame::capFactor(px.data(), grid::LED_COUNT, tuning::POWER, 2500);
  CHECK(f < 1.0f);
  frame::scale(px.data(), grid::LED_COUNT, f);
  const float after = frame::estimateMilliamps(px.data(), grid::LED_COUNT, tuning::POWER);
  CHECK(after <= 2500.0f);
  CHECK(after >= 2475.0f);
}

TEST_CASE("a frame under the cap is left alone") {
  std::vector<Rgb> px(grid::LED_COUNT, Rgb{0, 0, 0});
  px[3] = Rgb{255, 255, 255};
  CHECK(frame::capFactor(px.data(), grid::LED_COUNT, tuning::POWER, 2500) == 1.0f);
}

TEST_CASE("brightness percent to LED level") {
  CHECK(frame::levelFor(0) == 0);
  CHECK(frame::levelFor(100) == 255);
  CHECK(frame::levelFor(10) >= 1);
  for (int p = 1; p <= 100; ++p) CHECK(frame::levelFor(p) >= frame::levelFor(p - 1));
}

TEST_CASE("the development cap (USB power from a PC) still lights the words") {
  words::KeySet keys;
  keys.add(grid::SISCH);
  keys.add(grid::H7);
  std::vector<Rgb> out(grid::LED_COUNT);
  frame::render(keys, false, frame::warmWhite(30), 255, out.data());
  const float f = frame::capFactor(out.data(), grid::LED_COUNT, tuning::POWER, tuning::DEV_CAP_MA);
  CHECK(f > 0.1f);
  frame::scale(out.data(), grid::LED_COUNT, f);
  CHECK(frame::estimateMilliamps(out.data(), grid::LED_COUNT, tuning::POWER) <= tuning::DEV_CAP_MA);
}
