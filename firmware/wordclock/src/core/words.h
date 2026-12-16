#pragma once
// Time -> the keys to light. Mirrors words_for() in clock/phrases.py.
#include <stdint.h>

#include "generated/grid_keys.h"

namespace words {

enum class Style : uint8_t { Traditional, Mixed };

struct KeySet {
  uint32_t bits = 0;
  bool has(grid::Key k) const { return bits & (1u << k); }
  void add(grid::Key k) { bits |= 1u << k; }
  bool operator==(const KeySet& o) const { return bits == o.bits; }
  bool operator!=(const KeySet& o) const { return bits != o.bits; }
};

// hour 0-23 and minute 0-59, German local time. sisch: light 'S ISCH.
KeySet keysFor(int hour, int minute, Style style, bool sisch);

}  // namespace words
