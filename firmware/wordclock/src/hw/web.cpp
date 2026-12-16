#include "web.h"

#include <WebServer.h>
#include <WiFi.h>

#include "../app/app.h"
#include "../app/page_html.h"
#include "net.h"
#include "updater.h"

namespace web {
namespace {

WebServer server(80);

void sendText(int code, const String& text) { server.send(code, "text/plain; charset=utf-8", text); }

int argInt(const char* name, int fallback) {
  return server.hasArg(name) && server.arg(name).length() ? server.arg(name).toInt() : fallback;
}

void handleSettings() {
  settings::Settings s = app::currentSettings();
  if (server.hasArg("style")) s.style = server.arg("style") == "mixed" ? words::Style::Mixed : words::Style::Traditional;
  s.sisch = argInt("sisch", s.sisch) != 0;
  s.warmth = static_cast<uint8_t>(constrain(argInt("warmth", s.warmth), 0, 100));
  s.brightestPct = static_cast<uint8_t>(constrain(argInt("brightest", s.brightestPct), 0, 100));
  s.darkestPct = static_cast<uint8_t>(constrain(argInt("darkest", s.darkestPct), 0, 100));
  s.birthdayDay = static_cast<uint8_t>(constrain(argInt("bday_day", s.birthdayDay), 0, 31));
  s.birthdayMonth = static_cast<uint8_t>(constrain(argInt("bday_month", s.birthdayMonth), 0, 12));
  s.autoUpdate = argInt("auto_update", s.autoUpdate) != 0;
  app::applySettings(s);
  server.send(200, "application/json", app::statusJson());
}

void handleTime() {
  const String ms = server.arg("utc_ms");
  const long long v = atoll(ms.c_str());
  if (v < 1700000000000LL) {
    sendText(400, "utc_ms missing or before 2023");
    return;
  }
  app::setTimeFromPhone(static_cast<int64_t>(v / 1000));
  sendText(200, "ok");
}

void handleWifi() {
  const String ssid = server.arg("ssid");
  if (ssid.isEmpty() || ssid.length() > 32 || server.arg("pass").length() > 63) {
    sendText(400, "network name (1-32 characters) and password (up to 63) please");
    return;
  }
  net::joinHome(ssid, server.arg("pass"));
  sendText(200, "joining");
}

void handleScanResult() {
  String json;
  if (!net::scanResult(json)) {
    sendText(202, "scanning");
    return;
  }
  server.send(200, "application/json", json);
}

// Phones probe a few URLs after joining a WiFi; redirecting them opens the page by itself.
void handleNotFound() {
  if (server.client().localIP() == WiFi.softAPIP()) {
    server.sendHeader("Location", "http://192.168.4.1/", true);
    server.send(302, "text/plain", "");
    return;
  }
  sendText(404, "not found");
}

}  // namespace

void begin() {
  server.on("/", HTTP_GET, [] { server.send(200, "text/html; charset=utf-8", PAGE_HTML); });
  server.on("/api/status", HTTP_GET, [] { server.send(200, "application/json", app::statusJson()); });
  server.on("/api/settings", HTTP_POST, handleSettings);
  server.on("/api/time", HTTP_POST, handleTime);
  server.on("/api/log", HTTP_GET, [] { sendText(200, app::logText()); });
  server.on("/api/scan", HTTP_POST, [] {
    net::scanStart();
    sendText(200, "scanning");
  });
  server.on("/api/scan", HTTP_GET, handleScanResult);
  server.on("/api/wifi", HTTP_POST, handleWifi);
  server.on("/api/wifi/forget", HTTP_POST, [] {
    net::forgetHome();
    sendText(200, "forgotten");
  });
  server.on("/api/preview", HTTP_POST, [] {
    app::preview(server.arg("pct").toFloat());
    sendText(200, "ok");
  });
  server.on("/api/test", HTTP_POST, [] {
    const String r = app::startTest(server.arg("mode"));
    if (r.isEmpty()) sendText(400, "unknown test");
    else sendText(200, r);
  });
  server.on("/api/update/check", HTTP_POST, [] { sendText(200, app::checkUpdateNow()); });
  server.on(
      "/update", HTTP_POST,
      [] {
        String message;
        const bool ok = updater::uploadFinish(message);
        sendText(ok ? 200 : 500, message);
        if (ok) {
          delay(500);
          ESP.restart();
        }
      },
      [] {
        HTTPUpload& up = server.upload();
        if (up.status == UPLOAD_FILE_START) updater::uploadStart();
        else if (up.status == UPLOAD_FILE_WRITE) updater::uploadWrite(up.buf, up.currentSize);
        else if (up.status == UPLOAD_FILE_END) updater::uploadEnd();
        else if (up.status == UPLOAD_FILE_ABORTED) updater::uploadAbort();
      });
  server.onNotFound(handleNotFound);
  server.begin();
}

void loop() { server.handleClient(); }

void restart() {
  server.stop();
  server.begin();
}

}  // namespace web
