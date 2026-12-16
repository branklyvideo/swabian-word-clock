#include "net.h"

#include <DNSServer.h>
#include <ESPmDNS.h>
#include <WiFi.h>
#include <esp_sntp.h>

#include "../app/app.h"
#include "../app/config.h"
#include "../core/jsonesc.h"
#include "store.h"

namespace net {
namespace {

DNSServer dns;
String apPass, ssid, pass;
bool on = false, wasUp = false;
uint32_t lastAttemptMs = 0;
int attempts = 0;
volatile bool ntpSynced = false;
volatile int64_t ntpUtc = 0;
bool scanning = false;

void onSntp(struct timeval* tv) {
  ntpUtc = tv->tv_sec;
  ntpSynced = true;
}

void startRadio() {
  WiFi.persistent(false);
  WiFi.setHostname(MDNS_HOST);
  WiFi.mode(WIFI_AP_STA);
  WiFi.softAP(AP_SSID, apPass.c_str());
  WiFi.setTxPower(WIFI_TX_POWER);
  WiFi.setAutoReconnect(false);
  dns.setErrorReplyCode(DNSReplyCode::NoError);
  dns.start(53, "*", WiFi.softAPIP());
  if (MDNS.begin(MDNS_HOST)) MDNS.addService("http", "tcp", 80);
  on = true;
  wasUp = false;
  attempts = 0;
  lastAttemptMs = 0;
}

}  // namespace

void begin(const String& apPassword) {
  apPass = apPassword;
  ssid = store::homeSsid();
  pass = store::homePass();
  startRadio();
}

void loop(uint32_t nowMs) {
  if (!on) return;
  dns.processNextRequest();
  if (ssid.isEmpty()) return;
  const bool up = WiFi.status() == WL_CONNECTED;
  if (up != wasUp) {
    wasUp = up;
    if (up) {
      attempts = 0;
      app::logEvent("home WiFi connected, %s", WiFi.localIP().toString().c_str());
    } else {
      app::logEvent("home WiFi lost");
    }
  }
  if (up) return;
  // try at once, then twice every 30 s, then every 5 minutes (scanning disturbs the setup WiFi)
  const uint32_t wait = attempts == 0 ? 0 : attempts < 3 ? 30000 : 300000;
  if (attempts == 0 || nowMs - lastAttemptMs >= wait) {
    WiFi.begin(ssid.c_str(), pass.c_str());
    lastAttemptMs = nowMs;
    ++attempts;
  }
}

bool phoneOnAp() { return on && WiFi.softAPgetStationNum() > 0; }

void joinHome(const String& s, const String& p) {
  ssid = s;
  pass = p;
  store::setHome(s, p);
  WiFi.disconnect(false);
  attempts = 0;
  app::logEvent("joining home WiFi \"%s\"", s.c_str());
}

void forgetHome() {
  store::forgetHome();
  ssid = "";
  pass = "";
  WiFi.disconnect(false);
  app::logEvent("home WiFi forgotten");
}

bool homeUp() { return on && !ssid.isEmpty() && WiFi.status() == WL_CONNECTED; }
String homeSsid() { return ssid; }
String homeIp() { return homeUp() ? WiFi.localIP().toString() : String(""); }

void startNtp() {
  sntp_set_time_sync_notification_cb(onSntp);
  sntp_set_sync_interval(6UL * 3600UL * 1000UL);
  configTime(0, 0, "pool.ntp.org", "time.google.com", "time.cloudflare.com");
}

bool ntpPoll(int64_t& utc) {
  if (!ntpSynced) return false;
  ntpSynced = false;
  utc = ntpUtc;
  return true;
}

void radioOff() {
  if (!on) return;
  MDNS.end();
  dns.stop();
  WiFi.disconnect(true);
  WiFi.softAPdisconnect(true);
  WiFi.mode(WIFI_OFF);
  on = false;
  scanning = false;
}

void radioOn() {
  if (!on) startRadio();
}

bool radioIsOn() { return on; }

void scanStart() {
  if (!on || scanning) return;
  WiFi.scanDelete();
  scanning = WiFi.scanNetworks(true) == WIFI_SCAN_RUNNING;
}

bool scanResult(String& json) {
  const int n = WiFi.scanComplete();
  if (n == WIFI_SCAN_RUNNING) return false;
  scanning = false;
  json = "[";
  for (int i = 0; i < n; ++i) {
    char name[100];
    jsonesc::escape(WiFi.SSID(i).c_str(), name, sizeof(name));
    if (!name[0]) continue;
    if (json.length() > 1) json += ",";
    json += "{\"ssid\":\"" + String(name) + "\",\"rssi\":" + String(WiFi.RSSI(i)) +
            ",\"secure\":" + (WiFi.encryptionType(i) == WIFI_AUTH_OPEN ? "false" : "true") + "}";
  }
  json += "]";
  return true;
}

}  // namespace net
