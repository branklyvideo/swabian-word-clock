#include "dcf_pin.h"

#include <Arduino.h>
#include <esp_timer.h>
#include <soc/gpio_reg.h>

#include "../app/config.h"

namespace dcfpin {
namespace {

constexpr uint8_t SIZE = 64;  // power of two
volatile uint32_t ringMs[SIZE];
volatile uint8_t ringLevel[SIZE];
volatile uint8_t head = 0, tail = 0;

void IRAM_ATTR onChange() {
  const uint8_t next = (head + 1) & (SIZE - 1);
  if (next == tail) return;  // full: drop
  ringMs[head] = static_cast<uint32_t>(esp_timer_get_time() / 1000);
  ringLevel[head] = (REG_READ(GPIO_IN_REG) >> PIN_DCF) & 1;
  head = next;
}

}  // namespace

void begin() {
  pinMode(PIN_DCF, INPUT_PULLUP);
  attachInterrupt(PIN_DCF, onChange, CHANGE);
}

bool pop(uint32_t& ms, bool& level) {
  if (tail == head) return false;
  ms = ringMs[tail];
  level = ringLevel[tail];
  tail = (tail + 1) & (SIZE - 1);
  return true;
}

}  // namespace dcfpin
