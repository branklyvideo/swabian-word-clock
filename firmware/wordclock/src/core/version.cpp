#include "version.h"

namespace version {
namespace {

bool number(const char*& p, int& out) {
  int digits = 0, v = 0;
  while (*p >= '0' && *p <= '9') {
    if (++digits > 5) return false;
    v = v * 10 + (*p++ - '0');
  }
  out = v;
  return digits > 0;
}

}  // namespace

bool parse(const char* s, V& out) {
  const char* p = s;
  if (*p == 'v') ++p;
  V v{};
  if (!number(p, v.major) || *p++ != '.' || !number(p, v.minor) || *p++ != '.' || !number(p, v.patch)) return false;
  while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') ++p;
  if (*p) return false;
  out = v;
  return true;
}

int compare(const V& a, const V& b) {
  if (a.major != b.major) return a.major < b.major ? -1 : 1;
  if (a.minor != b.minor) return a.minor < b.minor ? -1 : 1;
  if (a.patch != b.patch) return a.patch < b.patch ? -1 : 1;
  return 0;
}

}  // namespace version
