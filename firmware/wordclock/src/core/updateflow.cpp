#include "updateflow.h"

#include <string.h>

namespace updateflow {
namespace {

constexpr const char* UPLOAD = "upload";

void copy(char (&dst)[16], const char* src) {
  strncpy(dst, src, sizeof(dst) - 1);
  dst[sizeof(dst) - 1] = '\0';
}

}  // namespace

void downloaded(State& s, const char* version) { copy(s.pending, version); }
void uploaded(State& s) { copy(s.pending, UPLOAD); }

Boot onBoot(State& s, bool pendingVerify) {
  if (pendingVerify) return Boot::Trial;
  if (!s.pending[0]) return Boot::Normal;
  if (strcmp(s.pending, UPLOAD) != 0) copy(s.bad, s.pending);
  s.pending[0] = '\0';
  return Boot::RolledBack;
}

void markedValid(State& s) { s.pending[0] = '\0'; }

bool mayInstall(const State& s, const char* version) { return strcmp(s.bad, version) != 0; }

}  // namespace updateflow
