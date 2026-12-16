#pragma once
// DCF77: frame encoder (for tests and the injection build), frame decoder and pulse decoder.
#include <stdint.h>

namespace dcf77 {

struct Frame {
  int year, month, day, weekday, hour, minute;  // German local time of the minute; weekday ISO 1..7
  bool cest;
  bool leapAnnounce;
};

// bits[0..58] (and bits[59] = 0 when leapAnnounce): bit 20 = 1, 17/18 = CEST/CET, even parity at 28, 35, 58.
void encode(const Frame& f, uint8_t bits[60]);

// count is 59, or 60 for a leap-second minute (bit 19 set, bit 59 = 0).
bool decodeBits(const uint8_t* bits, int count, Frame& out);

class Decoder {
 public:
  void reset();
  // Feed every change of the receiver's output. Returns true when the frame that just ended
  // decodes and is exactly one minute after the previous good frame.
  bool onEdge(uint32_t ms, bool level);
  int64_t utc() const { return utc_; }            // UTC of the minute that began at markerMs()
  uint32_t markerMs() const { return markerMs_; }  // start of that minute's first pulse
  int polarity() const { return polarity_; }       // -1 unknown, 1 = pulses high, 0 = pulses low

 private:
  void commit(uint32_t ms, bool level);
  void onPulseStart(uint32_t ms);
  void onPulseEnd(uint32_t ms);
  void detectPolarity(bool endedLevel, uint32_t duration);
  bool endFrame(uint32_t ms);

  // spike filter
  bool hasPending_ = false;
  uint32_t pendingMs_ = 0;
  bool pendingLevel_ = false;
  // committed signal
  bool hasLast_ = false;
  uint32_t lastMs_ = 0;
  bool lastLevel_ = false;
  uint32_t prevDuration_ = 0;
  // polarity
  int polarity_ = -1;
  int good_[2] = {0, 0};
  int badFrames_ = 0;
  // frame
  bool inFrame_ = false;
  bool frameOk_ = false;
  bool hasPulseStart_ = false;
  uint32_t pulseStartMs_ = 0;
  uint8_t bits_[61] = {};
  int count_ = 0;
  bool result_ = false;
  // last good frame
  bool hasPrev_ = false;
  int64_t prevUtc_ = 0;
  int64_t utc_ = 0;
  uint32_t markerMs_ = 0;
};

}  // namespace dcf77
