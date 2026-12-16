#pragma once
// Firmware updates: the daily GitHub check, uploads from the page, and the rollback bookkeeping.
#include <Arduino.h>

namespace updater {

enum class Result { UpToDate, Installed, Failed, Skipped };

void bootCheck();               // at boot: a new version on trial, or a rollback that just happened
void loop(uint32_t uptimeS);    // marks a new version valid after 600 s
Result check(String& message);  // GitHub "latest"; Installed means: restart now

void uploadStart();
void uploadWrite(const uint8_t* data, size_t len);
void uploadEnd();
void uploadAbort();
bool uploadFinish(String& message);  // true: restart now

}  // namespace updater
