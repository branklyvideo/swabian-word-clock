#pragma once
// Room light -> brightness percent, eased so lamps switching on don't make the clock jump.
#include "settings.h"

namespace brightness {

float targetPct(float lux, const settings::Settings& s);
float fallbackPct(const settings::Settings& s);  // when the light sensor fails

class Easer {
 public:
  void reset(float pct) { value_ = pct; }
  float step(float targetPct, float dtSeconds);
  float value() const { return value_; }

 private:
  float value_ = 50;
};

}  // namespace brightness
