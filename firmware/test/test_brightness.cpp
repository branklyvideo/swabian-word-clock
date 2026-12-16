#include <cmath>

#include "core/brightness.h"
#include "doctest.h"

static settings::Settings range(int darkest, int brightest) {
  settings::Settings s;
  s.darkestPct = darkest;
  s.brightestPct = brightest;
  return s;
}

TEST_CASE("room light maps to brightness on a log scale") {
  const auto s = range(25, 90);
  CHECK(brightness::targetPct(0.0f, s) == doctest::Approx(25));
  CHECK(brightness::targetPct(1.0f, s) == doctest::Approx(25));
  CHECK(brightness::targetPct(300.0f, s) == doctest::Approx(90));
  CHECK(brightness::targetPct(70000.0f, s) == doctest::Approx(90));
  CHECK(brightness::targetPct(std::sqrt(300.0f), s) == doctest::Approx(57.5).epsilon(0.01));
}

TEST_CASE("a failed sensor holds the middle") {
  CHECK(brightness::fallbackPct(range(30, 90)) == doctest::Approx(60));
}

TEST_CASE("brightness eases over about 15 seconds") {
  brightness::Easer e;
  e.reset(20);
  CHECK(e.step(80, 15) == doctest::Approx(57.9).epsilon(0.02));
}

TEST_CASE("small changes inside the dead band are ignored") {
  brightness::Easer e;
  e.reset(20);
  CHECK(e.step(21, 1) == doctest::Approx(20));
}

TEST_CASE("easing converges") {
  brightness::Easer e;
  e.reset(50);
  for (int i = 0; i < 90; ++i) e.step(10, 1);
  CHECK(e.value() < 12);
}
