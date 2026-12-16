#pragma once
// Which time to show, and whether to trust it: the DS3231 first, the system clock as a fallback.
#include <stdint.h>

namespace timekeeper {

class Keeper {
 public:
  // One DS3231 read (ok = it answered with valid registers) and the system clock at that moment.
  void onRtcRead(bool ok, int64_t rtcUtc, bool oscStopped, int64_t systemUtc);
  void onSync(int64_t utc);                // internet, DCF77 or phone set the time (and the DS3231)
  bool systemNeedsSet(int64_t& utc);       // set the system clock from the DS3231 (at boot, on drift)
  bool valid() const { return valid_; }
  int64_t now() const { return now_; }
  bool rtcAnswering() const { return failures_ < 3; }

 private:
  bool valid_ = false;
  int64_t now_ = 0;
  bool systemValid_ = false;
  bool setSystem_ = false;
  int64_t setTo_ = 0;
  int failures_ = 0;
};

}  // namespace timekeeper
