#include "brightness.h"

#include <math.h>

#include "tuning.h"

namespace brightness {

float targetPct(float lux, const settings::Settings& s) {
  const float lo = s.darkestPct, hi = s.brightestPct;
  if (!(lux > tuning::LUX_DARK)) return lo;  // also catches NaN
  if (lux >= tuning::LUX_BRIGHT) return hi;
  const float f = log10f(lux / tuning::LUX_DARK) / log10f(tuning::LUX_BRIGHT / tuning::LUX_DARK);
  return lo + (hi - lo) * f;
}

float fallbackPct(const settings::Settings& s) { return (s.darkestPct + s.brightestPct) / 2.0f; }

float Easer::step(float target, float dtSeconds) {
  if (fabsf(target - value_) >= tuning::DEAD_BAND_PCT)
    value_ += (target - value_) * (1.0f - expf(-dtSeconds / tuning::EASE_SECONDS));
  return value_;
}

}  // namespace brightness
