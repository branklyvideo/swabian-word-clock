#include "testpattern.h"

namespace testpattern {
namespace {

constexpr frame::Rgb WALK = {80, 80, 80};
constexpr frame::Rgb ROW[3] = {{60, 0, 0}, {0, 60, 0}, {0, 0, 60}};
constexpr frame::Rgb WHITE = {25, 25, 25};
constexpr uint8_t WORD_LEVEL = 140;

void dark(frame::Rgb* out) {
  for (int i = 0; i < grid::LED_COUNT; ++i) out[i] = frame::Rgb{0, 0, 0};
}

void key(grid::Key k, frame::Rgb* out) {
  words::KeySet s;
  s.add(k);
  frame::render(s, false, frame::warmWhite(30), WORD_LEVEL, out);
}

}  // namespace

const char* name(Phase p) {
  switch (p) {
    case Phase::Walk: return "walk, one LED at a time";
    case Phase::Rows: return "rows in red, green, blue";
    case Phase::White: return "all white";
    case Phase::Words: return "words one by one";
    case Phase::Dots: return "corner dots";
    default: return "";
  }
}

uint32_t durationMs(Phase p) {
  switch (p) {
    case Phase::Walk: return WALK_MS * grid::LED_COUNT;
    case Phase::Rows: return 6000;
    case Phase::White: return 5000;
    case Phase::Words: return WORD_MS * grid::D1;  // every key before the corner dots
    case Phase::Dots: return DOT_MS * 4;
    default: return 0;
  }
}

Phase phaseAt(uint32_t ms, uint32_t& msInPhase) {
  uint32_t cycle = 0;
  for (int p = 0; p < static_cast<int>(Phase::COUNT); ++p) cycle += durationMs(static_cast<Phase>(p));
  ms %= cycle;
  for (int p = 0; p < static_cast<int>(Phase::COUNT); ++p) {
    const uint32_t d = durationMs(static_cast<Phase>(p));
    if (ms < d) {
      msInPhase = ms;
      return static_cast<Phase>(p);
    }
    ms -= d;
  }
  msInPhase = 0;
  return Phase::Walk;
}

int walkIndex(uint32_t msInPhase) {
  const int i = static_cast<int>(msInPhase / WALK_MS);
  return i < grid::LED_COUNT ? i : grid::LED_COUNT - 1;
}

int rowOf(int index) {
  for (int r = 0; r < grid::ROW_COUNT; ++r)
    if (index >= grid::ROW_FIRST[r] && index < grid::ROW_FIRST[r + 1]) return r;
  return -1;
}

void render(Phase p, uint32_t ms, frame::Rgb* out) {
  dark(out);
  switch (p) {
    case Phase::Walk:
      out[walkIndex(ms)] = WALK;
      break;
    case Phase::Rows:
      for (int i = 0; i < grid::LED_COUNT; ++i)
        if (rowOf(i) >= 0) out[i] = ROW[rowOf(i) % 3];
      break;
    case Phase::White:
      for (int i = 0; i < grid::LED_COUNT; ++i) out[i] = WHITE;
      break;
    case Phase::Words:
      key(static_cast<grid::Key>(ms / WORD_MS % grid::D1), out);
      break;
    case Phase::Dots:
      key(static_cast<grid::Key>(grid::D1 + ms / DOT_MS % 4), out);
      break;
    default:
      break;
  }
}

}  // namespace testpattern
