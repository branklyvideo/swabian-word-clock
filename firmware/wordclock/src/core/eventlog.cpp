#include "eventlog.h"

namespace eventlog {

void Log::add(uint32_t uptimeS, int64_t utc, const char* text) {
  int slot;
  if (size_ < CAPACITY) {
    slot = (start_ + size_++) % CAPACITY;
  } else {
    slot = start_;
    start_ = (start_ + 1) % CAPACITY;
  }
  Entry& e = entries_[slot];
  e.uptimeS = uptimeS;
  e.utc = utc;
  int i = 0;
  for (; text[i] && i < static_cast<int>(sizeof(e.text)) - 1; ++i) e.text[i] = text[i];
  e.text[i] = '\0';
}

}  // namespace eventlog
