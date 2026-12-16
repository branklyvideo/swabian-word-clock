#include "schedule.h"

#include "germantime.h"

namespace schedule {

bool ntpDue(uint32_t uptimeS, bool everTried, uint32_t lastTryS, bool lastOk) {
  if (!everTried) return true;
  return uptimeS - lastTryS >= (lastOk ? 6u * 3600u : 30u * 60u);
}

bool DcfPlanner::listen(const DcfInputs& in) {
  const uint32_t dt = hasLast_ ? in.uptimeS - lastUptimeS_ : 0;
  const bool listenedBefore = lastListened_;
  hasLast_ = true;
  lastUptimeS_ = in.uptimeS;
  bool result = false;

  if (!in.timeValid) {
    dayLeftS_ = 0;
    result = !in.phoneOnAp && !in.homeUp && in.uptimeS % 1800 >= 1200;  // WiFi first, then listen
  } else if (in.lastSyncUtc != 0 && in.nowUtc - in.lastSyncUtc < 86400) {
    dayLeftS_ = 0;
  } else {
    const germantime::Civil c = germantime::toLocal(in.nowUtc).civil;
    const int minute = c.hour * 60 + c.minute;
    const uint32_t ymd = static_cast<uint32_t>(c.year * 10000 + c.month * 100 + c.day);
    for (int w = 0; w < 2; ++w) {
      const int start = w == 0 ? 11 * 60 : 16 * 60;
      const uint32_t key = ymd * 10 + w;
      if (minute >= start && minute < start + 10 && armedKey_ != key) {
        armedKey_ = key;
        dayLeftS_ = 600;
      }
    }
    if (minute >= 20 * 60) dayLeftS_ = 0;
    if (!in.phoneOnAp) {
      if (minute >= 2 * 60 && minute < 4 * 60) {
        result = true;
      } else if (dayLeftS_ > 0) {
        if (listenedBefore) dayLeftS_ -= static_cast<int>(dt);
        result = dayLeftS_ > 0;
      }
    }
  }
  lastListened_ = result;
  return result;
}

int updateMinute(uint32_t random) { return 13 * 60 + static_cast<int>(random % 240); }

bool updateDue(uint32_t todayYmd, int minuteOfDay, uint32_t lastCheckYmd, int chosenMinute) {
  return todayYmd != lastCheckYmd && minuteOfDay >= chosenMinute;
}

}  // namespace schedule
