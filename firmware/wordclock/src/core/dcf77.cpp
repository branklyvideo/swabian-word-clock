#include "dcf77.h"

#include "germantime.h"

namespace dcf77 {
namespace {

constexpr uint32_t SPIKE_MS = 40;
constexpr uint32_t MARKER_GAP_MS = 1500;

void putBcd(uint8_t* bits, int first, int width, int value) {
  static const int weights[8] = {1, 2, 4, 8, 10, 20, 40, 80};
  int v = value;
  for (int i = width - 1; i >= 0; --i) {
    const bool on = v >= weights[i];
    bits[first + i] = on;
    if (on) v -= weights[i];
  }
}

bool getBcd(const uint8_t* bits, int first, int width, int lo, int hi, int& out) {
  static const int weights[8] = {1, 2, 4, 8, 10, 20, 40, 80};
  int units = 0, tens = 0;
  for (int i = 0; i < width; ++i)
    if (bits[first + i]) (i < 4 ? units : tens) += weights[i];
  if (units > 9) return false;
  out = units + tens;
  return out >= lo && out <= hi;
}

uint8_t parity(const uint8_t* bits, int from, int to) {  // even parity over [from, to)
  uint8_t p = 0;
  for (int i = from; i < to; ++i) p ^= bits[i] & 1;
  return p;
}

}  // namespace

void encode(const Frame& f, uint8_t bits[60]) {
  for (int i = 0; i < 60; ++i) bits[i] = 0;
  bits[17] = f.cest;
  bits[18] = !f.cest;
  bits[19] = f.leapAnnounce;
  bits[20] = 1;
  putBcd(bits, 21, 7, f.minute);
  bits[28] = parity(bits, 21, 28);
  putBcd(bits, 29, 6, f.hour);
  bits[35] = parity(bits, 29, 35);
  putBcd(bits, 36, 6, f.day);
  putBcd(bits, 42, 3, f.weekday);
  putBcd(bits, 45, 5, f.month);
  putBcd(bits, 50, 8, f.year % 100);
  bits[58] = parity(bits, 36, 58);
}

bool decodeBits(const uint8_t* bits, int count, Frame& out) {
  if (count == 60) {
    if (!bits[19] || bits[59]) return false;
  } else if (count != 59) {
    return false;
  }
  if (bits[0] || !bits[20] || bits[17] == bits[18]) return false;
  if (parity(bits, 21, 29) || parity(bits, 29, 36) || parity(bits, 36, 59)) return false;
  Frame f{};
  int yy = 0;
  if (!getBcd(bits, 21, 7, 0, 59, f.minute) || !getBcd(bits, 29, 6, 0, 23, f.hour) ||
      !getBcd(bits, 36, 6, 1, 31, f.day) || !getBcd(bits, 42, 3, 1, 7, f.weekday) ||
      !getBcd(bits, 45, 5, 1, 12, f.month) || !getBcd(bits, 50, 8, 0, 99, yy))
    return false;
  f.year = 2000 + yy;
  f.cest = bits[17];
  f.leapAnnounce = bits[19];
  out = f;
  return true;
}

void Decoder::reset() { *this = Decoder(); }

bool Decoder::onEdge(uint32_t ms, bool level) {
  result_ = false;
  if (hasPending_) {
    if (level != pendingLevel_ && ms - pendingMs_ < SPIKE_MS) {
      hasPending_ = false;  // a spike or dropout: drop both changes
      return false;
    }
    commit(pendingMs_, pendingLevel_);
  }
  if (hasLast_ && level == lastLevel_ && !hasPending_) return result_;  // no change
  hasPending_ = true;
  pendingMs_ = ms;
  pendingLevel_ = level;
  return result_;
}

void Decoder::commit(uint32_t ms, bool level) {
  hasPending_ = false;
  if (hasLast_ && level == lastLevel_) return;
  if (hasLast_) {
    const uint32_t duration = ms - lastMs_;
    detectPolarity(lastLevel_, duration);
    if (polarity_ >= 0) {
      if (level == (polarity_ == 1)) onPulseStart(ms);
      else onPulseEnd(ms);
    }
    prevDuration_ = duration;
  }
  hasLast_ = true;
  lastMs_ = ms;
  lastLevel_ = level;
}

void Decoder::detectPolarity(bool endedLevel, uint32_t duration) {
  const int l = endedLevel ? 1 : 0;
  const bool looksLikePulse = duration >= 70 && duration <= 260 && prevDuration_ >= 700 && prevDuration_ <= 1950;
  good_[l] = looksLikePulse ? good_[l] + 1 : 0;
  if (polarity_ < 0 && good_[l] >= 5) {
    polarity_ = l;
    inFrame_ = false;
    hasPulseStart_ = false;
  }
}

void Decoder::onPulseStart(uint32_t ms) {
  if (hasPulseStart_) {
    const uint32_t gap = ms - pulseStartMs_;
    if (gap > MARKER_GAP_MS) {
      if (inFrame_) result_ = endFrame(ms) || result_;
      inFrame_ = true;
      frameOk_ = true;
      count_ = 0;
    } else if (gap < 800) {
      frameOk_ = false;  // pulses too close: noise
    }
  }
  hasPulseStart_ = true;
  pulseStartMs_ = ms;
}

void Decoder::onPulseEnd(uint32_t ms) {
  if (!inFrame_ || !hasPulseStart_) return;
  const uint32_t d = ms - pulseStartMs_;
  uint8_t bit;
  if (d >= 70 && d <= 140) bit = 0;
  else if (d >= 150 && d <= 260) bit = 1;
  else { frameOk_ = false; return; }
  if (count_ < 61) bits_[count_] = bit;
  ++count_;
}

bool Decoder::endFrame(uint32_t ms) {
  Frame f{};
  if (!frameOk_ || count_ > 60 || !decodeBits(bits_, count_, f)) {
    hasPrev_ = false;
    if (++badFrames_ >= 5) {
      polarity_ = -1;
      good_[0] = good_[1] = 0;
      badFrames_ = 0;
      inFrame_ = false;
    }
    return false;
  }
  badFrames_ = 0;
  const int64_t t =
      germantime::localToUtc(germantime::Civil{f.year, f.month, f.day, f.hour, f.minute, 0, f.weekday}, f.cest);
  const bool consecutive = hasPrev_ && t == prevUtc_ + 60;
  hasPrev_ = true;
  prevUtc_ = t;
  if (consecutive) {
    utc_ = t;
    markerMs_ = ms;
  }
  return consecutive;
}

}  // namespace dcf77
