#include "core/updateflow.h"
#include "doctest.h"

using updateflow::Boot;

TEST_CASE("a reset during a download leaves no trace: the version is tried again") {
  updateflow::State s;  // the download of 0.1.1 started, then power was lost
  CHECK(updateflow::onBoot(s, false) == Boot::Normal);
  CHECK(updateflow::mayInstall(s, "0.1.1"));
}

TEST_CASE("a version that fails its trial is never installed again") {
  updateflow::State s;
  updateflow::downloaded(s, "0.1.1");
  CHECK(updateflow::onBoot(s, true) == Boot::Trial);  // new image, pending verify
  CHECK(updateflow::onBoot(s, false) == Boot::RolledBack);  // it crashed: the old image runs
  CHECK_FALSE(updateflow::mayInstall(s, "0.1.1"));
  CHECK(updateflow::mayInstall(s, "0.1.2"));
  CHECK(updateflow::onBoot(s, false) == Boot::Normal);
}

TEST_CASE("a version that passes its trial leaves nothing pending") {
  updateflow::State s;
  updateflow::downloaded(s, "0.1.1");
  CHECK(updateflow::onBoot(s, true) == Boot::Trial);
  updateflow::markedValid(s);
  CHECK(updateflow::onBoot(s, false) == Boot::Normal);
  CHECK(updateflow::mayInstall(s, "0.1.2"));
}

TEST_CASE("a rolled-back upload doesn't blacklist any version") {
  updateflow::State s;
  updateflow::uploaded(s);
  CHECK(updateflow::onBoot(s, false) == Boot::RolledBack);
  CHECK(updateflow::mayInstall(s, "0.1.1"));
  CHECK(s.bad[0] == '\0');
}
