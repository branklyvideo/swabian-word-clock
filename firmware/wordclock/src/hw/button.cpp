#include "button.h"

#include <Arduino.h>

#include "../app/config.h"

namespace button {
namespace {

bool pressed = false, armed = false;
uint32_t pressedAt = 0, lastChange = 0;

}  // namespace

void begin() { pinMode(PIN_BUTTON, INPUT_PULLUP); }

Action poll(uint32_t nowMs) {
  const bool down = digitalRead(PIN_BUTTON) == LOW;
  if (down != pressed && nowMs - lastChange >= 30) {  // 30 ms debounce
    lastChange = nowMs;
    pressed = down;
    if (down) {
      pressedAt = nowMs;
      armed = false;
    } else {
      const uint32_t held = nowMs - pressedAt;
      if (held >= 10000) return Action::FactoryReset;
      if (held >= 3000) return Action::Restart;
    }
  }
  if (pressed && !armed && nowMs - pressedAt >= 10000) {
    armed = true;
    return Action::FactoryResetArmed;
  }
  return Action::None;
}

}  // namespace button
