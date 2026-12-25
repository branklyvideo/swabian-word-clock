#pragma once
// Patterns for the hardware-test build: find bad solder joints, taps and the colour order.
#include <stdint.h>

#include "frame.h"

namespace testpattern {

enum class Phase : uint8_t { Walk, Rows, White, Words, Dots, COUNT };

constexpr uint32_t WALK_MS = 60;    // per LED
constexpr uint32_t WORD_MS = 800;   // per word
constexpr uint32_t DOT_MS = 1000;   // per corner dot

const char* name(Phase p);
uint32_t durationMs(Phase p);
Phase phaseAt(uint32_t msSinceStart, uint32_t& msInPhase);  // the phases repeat in order
int walkIndex(uint32_t msInPhase);
int rowOf(int index);                                       // -1 for a corner dot
void render(Phase p, uint32_t msInPhase, frame::Rgb* out);  // out[grid::LED_COUNT]; cap it before showing

}  // namespace testpattern
