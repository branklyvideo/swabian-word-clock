#pragma once
// The LED table of the build: the clock (default) or the 12-LED test piece.
#if defined(WORDCLOCK_TEST_PIECE)
#include "generated/leds_test_piece.h"
#else
#include "generated/leds_clock.h"
#endif
