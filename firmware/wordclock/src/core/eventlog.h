#pragma once
// The last 50 events, in RAM, for the setup page.
#include <stdint.h>

namespace eventlog {

struct Entry {
  uint32_t uptimeS;
  int64_t utc;  // 0 when the time wasn't valid
  char text[48];
};

class Log {
 public:
  static constexpr int CAPACITY = 50;
  void add(uint32_t uptimeS, int64_t utc, const char* text);
  int size() const { return size_; }
  const Entry& at(int i) const { return entries_[(start_ + i) % CAPACITY]; }  // 0 = oldest

 private:
  Entry entries_[CAPACITY] = {};
  int start_ = 0, size_ = 0;
};

}  // namespace eventlog
