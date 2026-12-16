#pragma once
// Both WiFis: the always-on setup WiFi (with captive DNS and mDNS) and the optional home WiFi.
#include <Arduino.h>

namespace net {

void begin(const String& apPassword);
void loop(uint32_t nowMs);
bool phoneOnAp();

void joinHome(const String& ssid, const String& pass);
void forgetHome();
bool homeUp();
String homeSsid();
String homeIp();

void startNtp();
bool ntpPoll(int64_t& utc);  // true once per internet time sync

void radioOff();  // both WiFis off (DCF77 listening)
void radioOn();
bool radioIsOn();

void scanStart();
bool scanResult(String& json);  // false while the scan is still running

}  // namespace net
