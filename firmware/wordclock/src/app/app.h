#pragma once
// Wires the modules together: time, display, WiFi, page, updates, DCF77.
#include <Arduino.h>

#include "../core/settings.h"

namespace app {

void begin();
void loop();
void logEvent(const char* fmt, ...);

// for the setup page
String statusJson();
settings::Settings currentSettings();
void applySettings(const settings::Settings& s);
void setTimeFromPhone(int64_t utc);
String logText();
String checkUpdateNow();
void preview(float pct);  // show this brightness for 10 s
String startTest(const String& mode);  // words, greeting, current, dcf, stop; "" = unknown

}  // namespace app
