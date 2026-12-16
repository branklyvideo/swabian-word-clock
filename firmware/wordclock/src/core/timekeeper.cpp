#include "timekeeper.h"

#include "germantime.h"

namespace timekeeper {

void Keeper::onRtcRead(bool ok, int64_t rtcUtc, bool oscStopped, int64_t systemUtc) {
  if (ok) failures_ = 0;
  else ++failures_;
  const bool rtcTrusted = ok && !oscStopped && germantime::civilFromUnix(rtcUtc).year >= 2026;
  if (rtcTrusted) {
    valid_ = true;
    now_ = rtcUtc;
    const int64_t drift = systemUtc - rtcUtc;
    if (drift > 2 || drift < -2) {  // at boot the system clock still says 1970
      setSystem_ = true;
      setTo_ = rtcUtc;
    }
    systemValid_ = true;
    return;
  }
  valid_ = systemValid_;
  now_ = systemUtc;
}

void Keeper::onSync(int64_t utc) {
  systemValid_ = true;
  valid_ = true;
  now_ = utc;
}

bool Keeper::systemNeedsSet(int64_t& utc) {
  if (!setSystem_) return false;
  setSystem_ = false;
  utc = setTo_;
  return true;
}

}  // namespace timekeeper
