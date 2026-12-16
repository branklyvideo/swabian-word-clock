#pragma once
// Bookkeeping for updates and rollbacks. "pending" is set only once a new image is completely
// written, so a reset during a download never counts as a failed version.
namespace updateflow {

struct State {
  char pending[16] = "";  // version on trial, or "upload"
  char bad[16] = "";      // version that failed its trial
};

enum class Boot { Normal, Trial, RolledBack };

void downloaded(State& s, const char* version);  // a GitHub image is written; restart next
void uploaded(State& s);                         // an uploaded image is written; restart next
Boot onBoot(State& s, bool pendingVerify);       // pendingVerify: the running image is on trial
void markedValid(State& s);
bool mayInstall(const State& s, const char* version);

}  // namespace updateflow
