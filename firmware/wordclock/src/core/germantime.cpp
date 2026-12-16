#include "germantime.h"

namespace germantime {
namespace {

// Howard Hinnant's algorithms: days since 1970-01-01 <-> civil date (proleptic Gregorian).
int64_t daysFromCivil(int64_t y, unsigned m, unsigned d) {
  y -= m <= 2;
  const int64_t era = (y >= 0 ? y : y - 399) / 400;
  const unsigned yoe = static_cast<unsigned>(y - era * 400);
  const unsigned doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1;
  const unsigned doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
  return era * 146097 + static_cast<int64_t>(doe) - 719468;
}

void civilFromDays(int64_t z, int& y, int& m, int& d) {
  z += 719468;
  const int64_t era = (z >= 0 ? z : z - 146096) / 146097;
  const unsigned doe = static_cast<unsigned>(z - era * 146097);
  const unsigned yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
  const unsigned doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
  const unsigned mp = (5 * doy + 2) / 153;
  d = static_cast<int>(doy - (153 * mp + 2) / 5 + 1);
  m = static_cast<int>(mp < 10 ? mp + 3 : mp - 9);
  y = static_cast<int>(static_cast<int64_t>(yoe) + era * 400 + (m <= 2));
}

int64_t floorDiv(int64_t a, int64_t b) { return a / b - ((a % b != 0) && ((a < 0) != (b < 0))); }

// 0 = Monday .. 6 = Sunday; day 0 (1970-01-01) was a Thursday.
int mondayBased(int64_t days) { return static_cast<int>(days + 3 - floorDiv(days + 3, 7) * 7); }

// 01:00 UTC on the last Sunday of the month.
int64_t lastSundayOneUtc(int year, int month) {
  const int nextY = month == 12 ? year + 1 : year, nextM = month == 12 ? 1 : month + 1;
  const int64_t last = daysFromCivil(nextY, nextM, 1) - 1;
  return (last - (mondayBased(last) + 1) % 7) * 86400 + 3600;
}

}  // namespace

Civil civilFromUnix(int64_t t) {
  const int64_t days = floorDiv(t, 86400);
  const int64_t secs = t - days * 86400;
  Civil c{};
  civilFromDays(days, c.year, c.month, c.day);
  c.hour = static_cast<int>(secs / 3600);
  c.minute = static_cast<int>(secs / 60 % 60);
  c.second = static_cast<int>(secs % 60);
  c.weekday = mondayBased(days) + 1;
  return c;
}

int64_t unixFromCivil(const Civil& c) {
  return daysFromCivil(c.year, c.month, c.day) * 86400 + c.hour * 3600 + c.minute * 60 + c.second;
}

bool isSummerTime(int64_t utc) {
  const int year = civilFromUnix(utc).year;
  return utc >= lastSundayOneUtc(year, 3) && utc < lastSundayOneUtc(year, 10);
}

Local toLocal(int64_t utc) {
  const bool cest = isSummerTime(utc);
  return Local{civilFromUnix(utc + (cest ? 7200 : 3600)), cest};
}

int64_t localToUtc(const Civil& local, bool cest) { return unixFromCivil(local) - (cest ? 7200 : 3600); }

}  // namespace germantime
