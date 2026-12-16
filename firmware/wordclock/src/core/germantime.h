#pragma once
// Civil dates and German time (CET/CEST). All instants are int64_t Unix seconds UTC.
#include <stdint.h>

namespace germantime {

struct Civil {
  int year, month, day, hour, minute, second;
  int weekday;  // ISO: 1 = Monday .. 7 = Sunday
};

Civil civilFromUnix(int64_t t);
int64_t unixFromCivil(const Civil& c);  // weekday is ignored

// CEST from 01:00 UTC on the last Sunday of March to 01:00 UTC on the last Sunday of October.
bool isSummerTime(int64_t utc);

struct Local {
  Civil civil;
  bool cest;
};
Local toLocal(int64_t utc);
int64_t localToUtc(const Civil& local, bool cest);

}  // namespace germantime
