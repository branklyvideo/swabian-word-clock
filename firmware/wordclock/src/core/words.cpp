#include "words.h"

namespace words {

KeySet keysFor(int hour, int minute, Style style, bool sisch) {
  const grid::Step& step =
      (style == Style::Mixed ? grid::STEPS_MIXED : grid::STEPS_TRADITIONAL)[minute / 5];
  KeySet s;
  if (sisch) s.add(grid::SISCH);
  for (int i = 0; i < step.count; ++i) s.add(step.words[i]);
  s.add(static_cast<grid::Key>(grid::H0 + (hour + step.plus) % 12));
  for (int d = 0; d < minute % 5; ++d) s.add(static_cast<grid::Key>(grid::D1 + d));
  return s;
}

}  // namespace words
