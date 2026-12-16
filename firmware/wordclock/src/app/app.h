#pragma once
// Wires the modules together: time, display, WiFi, page, updates, DCF77.
#include <Arduino.h>

#include "../core/settings.h"

namespace app {

void begin();
void loop();
void logEvent(const char* fmt, ...);

}  // namespace app
