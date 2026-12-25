#include <string>
#include <vector>

#include "core/leds_table.h"
#include "core/testpattern.h"
#include "doctest.h"

using frame::Rgb;
using testpattern::Phase;

static std::vector<Rgb> frameOf(Phase p, uint32_t ms) {
  std::vector<Rgb> out(grid::LED_COUNT, Rgb{9, 9, 9});
  testpattern::render(p, ms, out.data());
  return out;
}
static bool lit(const Rgb& c) { return c.r || c.g || c.b; }
static bool isKeyLed(grid::Key k, int index) {
  for (int i = grid::KEY_FIRST[k]; i < grid::KEY_FIRST[k + 1]; ++i)
    if (grid::KEY_LEDS[i].index == index) return true;
  return false;
}

TEST_CASE("the walk lights exactly one LED, moving along the chain") {
  CHECK(testpattern::walkIndex(0) == 0);
  CHECK(testpattern::walkIndex(testpattern::WALK_MS * 57 + 5) == 57);
  const auto f = frameOf(Phase::Walk, testpattern::WALK_MS * 57 + 5);
  for (int i = 0; i < grid::LED_COUNT; ++i) CHECK(lit(f[i]) == (i == 57));
  CHECK(testpattern::durationMs(Phase::Walk) == testpattern::WALK_MS * grid::LED_COUNT);
}

TEST_CASE("row of a chain index; the corner dots belong to no row") {
  CHECK(testpattern::rowOf(0) == 0);
  CHECK(testpattern::rowOf(grid::ROW_FIRST[1] - 1) == 0);
  CHECK(testpattern::rowOf(grid::ROW_FIRST[1]) == 1);
  CHECK(testpattern::rowOf(grid::ROW_FIRST[grid::ROW_COUNT] - 1) == grid::ROW_COUNT - 1);
  CHECK(testpattern::rowOf(grid::ROW_FIRST[grid::ROW_COUNT]) == -1);
}

TEST_CASE("rows light red, green, blue in turn; the dots stay dark") {
  const auto f = frameOf(Phase::Rows, 0);
  const Rgb r = f[grid::ROW_FIRST[0]], g = f[grid::ROW_FIRST[1]], b = f[grid::ROW_FIRST[2]];
  CHECK((r.r > 0 && r.g == 0 && r.b == 0));
  CHECK((g.g > 0 && g.r == 0 && g.b == 0));
  CHECK((b.b > 0 && b.r == 0 && b.g == 0));
  for (int i = 0; i < grid::LED_COUNT; ++i) CHECK(lit(f[i]) == (testpattern::rowOf(i) >= 0));
}

TEST_CASE("white lights every LED, all three colours equal") {
  for (const Rgb& c : frameOf(Phase::White, 0)) {
    CHECK(c.r > 0);
    CHECK(c.r == c.g);
    CHECK(c.g == c.b);
  }
}

TEST_CASE("words light one key at a time, the corner dots one at a time") {
  auto f = frameOf(Phase::Words, 0);
  for (int i = 0; i < grid::LED_COUNT; ++i) CHECK(lit(f[i]) == isKeyLed(grid::SISCH, i));
  f = frameOf(Phase::Words, testpattern::WORD_MS * 1 + 1);
  for (int i = 0; i < grid::LED_COUNT; ++i) CHECK(lit(f[i]) == isKeyLed(grid::DREI, i));
  CHECK(testpattern::durationMs(Phase::Words) == testpattern::WORD_MS * grid::D1);
  f = frameOf(Phase::Dots, testpattern::DOT_MS * 2 + 1);
  for (int i = 0; i < grid::LED_COUNT; ++i) CHECK(lit(f[i]) == isKeyLed(grid::D3, i));
}

TEST_CASE("phases cycle in order and have names") {
  uint32_t in = 0;
  CHECK(testpattern::phaseAt(0, in) == Phase::Walk);
  const uint32_t w = testpattern::durationMs(Phase::Walk);
  CHECK(testpattern::phaseAt(w + 10, in) == Phase::Rows);
  CHECK(in == 10);
  uint32_t cycle = 0;
  for (int p = 0; p < static_cast<int>(Phase::COUNT); ++p) cycle += testpattern::durationMs(static_cast<Phase>(p));
  CHECK(testpattern::phaseAt(cycle + 3, in) == Phase::Walk);
  CHECK(in == 3);
  CHECK(std::string(testpattern::name(Phase::White)) == "all white");
}
