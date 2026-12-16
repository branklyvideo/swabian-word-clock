#pragma once
// Everything kept in flash (Preferences namespace "wordclock").
#include <Arduino.h>

#include "../core/settings.h"

namespace store {

enum class Source : uint8_t { None, Rtc, Internet, Dcf77, Phone };

void begin();
settings::Settings load();
void save(const settings::Settings& s);
String apPassword();  // created on first use; survives factory reset
String homeSsid();
String homePass();
void setHome(const String& ssid, const String& pass);
void forgetHome();
String pendingVersion();
void setPendingVersion(const String& v);
String badVersion();
void setBadVersion(const String& v);
uint32_t bumpBootCount();
uint32_t bootCount();
int64_t lastSyncUtc();
Source lastSyncSource();
void setLastSync(int64_t utc, Source source);
uint32_t lastUpdateCheckYmd();
void setLastUpdateCheckYmd(uint32_t ymd);
void factoryReset();

}  // namespace store
