#pragma once
// A timed window on millis(), safe when millis() passes 2^31 and wraps at 2^32.
#include <stdint.h>

namespace timer {

class Window {
 public:
  void start(uint32_t nowMs, uint32_t durationMs) {
    active_ = true;
    startMs_ = nowMs;
    durationMs_ = durationMs;
  }
  bool on(uint32_t nowMs) {
    if (active_ && nowMs - startMs_ >= durationMs_) active_ = false;
    return active_;
  }

 private:
  bool active_ = false;
  uint32_t startMs_ = 0, durationMs_ = 0;
};

}  // namespace timer
