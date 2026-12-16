// Swabian word clock firmware. See docs/superpowers/specs/2026-12-15-firmware-design.md
#include "src/app/config.h"
#include "src/app/version_info.h"

void setup() {
  pinMode(PIN_BOARD_LED, OUTPUT);
  digitalWrite(PIN_BOARD_LED, HIGH);  // blue LED off
  Serial.begin(115200);
}

void loop() {
  Serial.printf("wordclock %s\n", WORDCLOCK_VERSION);
  delay(2000);
}
