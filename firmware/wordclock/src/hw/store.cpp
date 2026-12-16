#include "store.h"

#include <Preferences.h>
#include <esp_random.h>

#include "../core/password.h"

namespace store {
namespace {

Preferences prefs;

uint32_t hwRandom() { return esp_random(); }

}  // namespace

void begin() { prefs.begin("wordclock", false); }

settings::Settings load() {
  settings::Settings d, s;
  s.style = static_cast<words::Style>(prefs.getUChar("style", static_cast<uint8_t>(d.style)));
  s.sisch = prefs.getBool("sisch", d.sisch);
  s.warmth = prefs.getUChar("warmth", d.warmth);
  s.brightestPct = prefs.getUChar("bright", d.brightestPct);
  s.darkestPct = prefs.getUChar("dark", d.darkestPct);
  s.birthdayDay = prefs.getUChar("bday_d", d.birthdayDay);
  s.birthdayMonth = prefs.getUChar("bday_m", d.birthdayMonth);
  s.autoUpdate = prefs.getBool("auto_upd", d.autoUpdate);
  return settings::sanitize(s);
}

void save(const settings::Settings& s) {
  prefs.putUChar("style", static_cast<uint8_t>(s.style));
  prefs.putBool("sisch", s.sisch);
  prefs.putUChar("warmth", s.warmth);
  prefs.putUChar("bright", s.brightestPct);
  prefs.putUChar("dark", s.darkestPct);
  prefs.putUChar("bday_d", s.birthdayDay);
  prefs.putUChar("bday_m", s.birthdayMonth);
  prefs.putBool("auto_upd", s.autoUpdate);
}

String apPassword() {
  if (!prefs.isKey("ap_pass")) {
    char pw[11];
    password::make(hwRandom, pw);
    prefs.putString("ap_pass", pw);
  }
  return prefs.getString("ap_pass");
}

String homeSsid() { return prefs.getString("home_ssid", ""); }
String homePass() { return prefs.getString("home_pass", ""); }

void setHome(const String& ssid, const String& pass) {
  prefs.putString("home_ssid", ssid);
  prefs.putString("home_pass", pass);
}

void forgetHome() {
  prefs.remove("home_ssid");
  prefs.remove("home_pass");
}

String pendingVersion() { return prefs.getString("pending", ""); }
void setPendingVersion(const String& v) {
  if (v.isEmpty()) prefs.remove("pending");
  else prefs.putString("pending", v);
}
String badVersion() { return prefs.getString("bad", ""); }
void setBadVersion(const String& v) { prefs.putString("bad", v); }

uint32_t bootCount() { return prefs.getUInt("boots", 0); }
uint32_t bumpBootCount() {
  const uint32_t n = bootCount() + 1;
  prefs.putUInt("boots", n);
  return n;
}

int64_t lastSyncUtc() { return prefs.getLong64("last_sync", 0); }
Source lastSyncSource() { return static_cast<Source>(prefs.getUChar("sync_src", 0)); }
void setLastSync(int64_t utc, Source source) {
  prefs.putLong64("last_sync", utc);
  prefs.putUChar("sync_src", static_cast<uint8_t>(source));
}

uint32_t lastUpdateCheckYmd() { return prefs.getUInt("upd_ymd", 0); }
void setLastUpdateCheckYmd(uint32_t ymd) { prefs.putUInt("upd_ymd", ymd); }

void factoryReset() {
  const String pw = apPassword();
  const uint32_t boots = bootCount();
  prefs.clear();
  prefs.putString("ap_pass", pw);
  prefs.putUInt("boots", boots);
}

}  // namespace store
