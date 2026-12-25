// Swabian word clock firmware. See docs/superpowers/specs/2026-12-15-firmware-design.md
#if defined(WORDCLOCK_HWTEST)
#include "src/app/hwtest.h"

void setup() { hwtest::begin(); }

void loop() { hwtest::loop(); }
#else
#include "src/app/app.h"

// A new firmware starts "pending"; src/hw/updater marks it valid after 10 minutes of normal running.
extern "C" bool verifyRollbackLater() { return true; }

void setup() { app::begin(); }

void loop() { app::loop(); }
#endif
