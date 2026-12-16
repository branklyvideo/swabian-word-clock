#include "updater.h"

#include <HTTPClient.h>
#include <HTTPUpdate.h>
#include <NetworkClientSecure.h>
#include <Update.h>
#include <esp_ota_ops.h>

#include "../app/app.h"
#include "../app/config.h"
#include "../app/version_info.h"
#include "../core/updateflow.h"
#include "../core/version.h"
#include "net.h"
#include "store.h"

// The certificate bundle built into the core (CONFIG_MBEDTLS_CERTIFICATE_BUNDLE).
extern const uint8_t x509_crt_bundle_start[] asm("_binary_x509_crt_bundle_start");
extern const uint8_t x509_crt_bundle_end[] asm("_binary_x509_crt_bundle_end");

namespace updater {
namespace {

constexpr uint32_t TRIAL_S = 600;
bool onTrial = false;
bool uploadOk = false;

void secure(NetworkClientSecure& client) {
  client.setCACertBundle(x509_crt_bundle_start, x509_crt_bundle_end - x509_crt_bundle_start);
  client.setHandshakeTimeout(30);  // seconds; well under the 60 s loop watchdog
}

updateflow::State loadState() {
  updateflow::State s;
  strlcpy(s.pending, store::pendingVersion().c_str(), sizeof(s.pending));
  strlcpy(s.bad, store::badVersion().c_str(), sizeof(s.bad));
  return s;
}

void saveState(const updateflow::State& s) {
  store::setPendingVersion(s.pending);
  store::setBadVersion(s.bad);
}

}  // namespace

void bootCheck() {
  esp_ota_img_states_t state;
  const esp_partition_t* running = esp_ota_get_running_partition();
  const bool pendingVerify =
      esp_ota_get_state_partition(running, &state) == ESP_OK && state == ESP_OTA_IMG_PENDING_VERIFY;
  updateflow::State s = loadState();
  const String pending = s.pending;
  switch (updateflow::onBoot(s, pendingVerify)) {
    case updateflow::Boot::Trial:
      onTrial = true;
      app::logEvent("new firmware %s on trial for 10 minutes", WORDCLOCK_VERSION);
      break;
    case updateflow::Boot::RolledBack:
      saveState(s);
      app::logEvent("rolled back from %s", pending.c_str());
      break;
    case updateflow::Boot::Normal:
      break;
  }
}

void loop(uint32_t uptimeS) {
  if (!onTrial || uptimeS < TRIAL_S) return;
  onTrial = false;
  esp_ota_mark_app_valid_cancel_rollback();
  updateflow::State s = loadState();
  updateflow::markedValid(s);
  saveState(s);
  app::logEvent("firmware %s marked valid", WORDCLOCK_VERSION);
}

Result check(String& message) {
  if (!net::homeUp()) {
    message = "no home WiFi";
    return Result::Skipped;
  }
  NetworkClientSecure client;
  secure(client);
  HTTPClient http;
  http.setFollowRedirects(HTTPC_FORCE_FOLLOW_REDIRECTS);
  http.setTimeout(15000);
  String body;
  int code = -1;
  if (http.begin(client, String(REPO_LATEST) + "version.txt")) {
    code = http.GET();
    if (code == 200 && http.getSize() <= 64) body = http.getString();
    http.end();
  }
  version::V latest{}, own{};
  version::parse(WORDCLOCK_VERSION, own);
  if (!version::parse(body.c_str(), latest)) {
    message = "check failed (HTTP " + String(code) + ")";
    return Result::Failed;
  }
  const String v = String(latest.major) + "." + latest.minor + "." + latest.patch;
  if (version::compare(latest, own) <= 0) {
    message = "up to date (latest " + v + ")";
    return Result::UpToDate;
  }
  updateflow::State s = loadState();
  if (!updateflow::mayInstall(s, v.c_str())) {
    message = v + " failed before, not installing it again";
    return Result::Skipped;
  }
  httpUpdate.rebootOnUpdate(false);
  httpUpdate.setFollowRedirects(HTTPC_FORCE_FOLLOW_REDIRECTS);
  httpUpdate.onProgress([](int, int) { feedLoopWDT(); });
  NetworkClientSecure dl;
  secure(dl);
  const t_httpUpdate_return r = httpUpdate.update(dl, String(REPO_LATEST) + "firmware.bin");
  if (r == HTTP_UPDATE_OK) {
    updateflow::downloaded(s, v.c_str());  // only now: a reset during the download is no failure
    saveState(s);
    message = "installed " + v + ", restarting";
    return Result::Installed;
  }
  message = "download of " + v + " failed: " + httpUpdate.getLastErrorString();
  return Result::Failed;
}

void uploadStart() {
  uploadOk = Update.begin(UPDATE_SIZE_UNKNOWN);
  app::logEvent("firmware upload started");
}

void uploadWrite(const uint8_t* data, size_t len) {
  feedLoopWDT();
  if (uploadOk && Update.write(const_cast<uint8_t*>(data), len) != len) uploadOk = false;
}

void uploadEnd() {
  if (uploadOk) uploadOk = Update.end(true);
}

void uploadAbort() {
  Update.abort();
  uploadOk = false;
}

bool uploadFinish(String& message) {
  if (uploadOk) {
    updateflow::State s = loadState();
    updateflow::uploaded(s);
    saveState(s);
    message = "uploaded, restarting";
    app::logEvent("firmware uploaded, restarting");
    return true;
  }
  message = String("upload failed: ") + Update.errorString();
  if (Update.isRunning()) Update.abort();
  app::logEvent("%s", message.c_str());
  return false;
}

}  // namespace updater
