#pragma once
// When to ask for internet time, when to listen for DCF77, when to check for updates.
#include <stdint.h>

namespace schedule {

// Due at once, then every 6 hours after a success, or 30 minutes after a failure.
bool ntpDue(uint32_t uptimeS, bool everTried, uint32_t lastTryS, bool lastOk);

struct DcfInputs {
  bool timeValid;      // the clock has a trustworthy time
  int64_t nowUtc;      // only meaningful when timeValid
  int64_t lastSyncUtc; // last success of any source; 0 = never
  uint32_t uptimeS;
  bool phoneOnAp;      // a phone is connected to the setup WiFi
  bool homeUp;         // the home WiFi is connected (internet time will come first)
};

// Call about once a second; true = switch the WiFi off and listen.
// No valid time: 20 minutes WiFi, then 10 minutes listening (never while the home WiFi is up).
// Valid and synced within 24 h: never.
// Otherwise 02:00-04:00 local, and 600 s windows from 11:00 and 16:00 local. A phone on the
// setup WiFi blocks listening; a blocked day window keeps its 600 s until 20:00.
class DcfPlanner {
 public:
  bool listen(const DcfInputs& in);

 private:
  int dayLeftS_ = 0;
  uint32_t armedKey_ = 0;  // yyyymmdd * 10 + window, so each window arms once
  bool lastListened_ = false;
  bool hasLast_ = false;
  uint32_t lastUptimeS_ = 0;
};

int updateMinute(uint32_t random);  // a minute of the day in 13:00-16:59
bool updateDue(uint32_t todayYmd, int minuteOfDay, uint32_t lastCheckYmd, int chosenMinute);

}  // namespace schedule
