#include <utility>
#include <vector>

#include "core/dcf77.h"
#include "core/germantime.h"
#include "doctest.h"

using Edges = std::vector<std::pair<uint32_t, bool>>;

static dcf77::Frame frameFor(int y, int mo, int d, int h, int mi, bool cest, bool leap = false) {
  const int64_t utc = germantime::localToUtc(germantime::Civil{y, mo, d, h, mi, 0, 0}, cest);
  const int weekday = germantime::civilFromUnix(utc).weekday;
  return dcf77::Frame{y, mo, d, weekday, h, mi, cest, leap};
}

static int64_t utcOf(const dcf77::Frame& f) {
  return germantime::localToUtc(germantime::Civil{f.year, f.month, f.day, f.hour, f.minute, 0, 0}, f.cest);
}

// One pulse per second (100 ms = 0, 200 ms = 1) for the first n bits, then silence.
static void appendMinute(Edges& e, uint32_t startMs, const uint8_t* bits, int n, bool activeHigh) {
  for (int s = 0; s < n; ++s) {
    const uint32_t t = startMs + s * 1000u;
    e.push_back({t, activeHigh});
    e.push_back({t + (bits[s] ? 200u : 100u), !activeHigh});
  }
}

struct Hit {
  int64_t utc;
  uint32_t markerMs;
};

struct Run {
  std::vector<Hit> hits;
  int polarity = -1;
};

static Run feed(const Edges& edges) {
  dcf77::Decoder d;
  d.reset();
  Run r;
  for (const auto& [ms, level] : edges)
    if (d.onEdge(ms, level)) r.hits.push_back({d.utc(), d.markerMs()});
  r.polarity = d.polarity();
  return r;
}

constexpr uint32_t T0 = 10000;

// Frames sent back to back from T0; frame k is complete at the marker T0 + (k + 1) * 60000
// (61000 after a leap-second minute), where its minute begins. A final second-0 pulse ends the last.
static Edges signal(const std::vector<dcf77::Frame>& frames, bool activeHigh, int corruptFrame = -1) {
  Edges e;
  uint32_t start = T0;
  for (size_t k = 0; k < frames.size(); ++k) {
    uint8_t bits[60] = {};
    dcf77::encode(frames[k], bits);
    const int n = frames[k].leapAnnounce ? 60 : 59;
    if (static_cast<int>(k) == corruptFrame) bits[22] ^= 1;  // a minute bit: parity fails
    appendMinute(e, start, bits, n, activeHigh);
    start += n == 60 ? 61000 : 60000;
  }
  const uint8_t zero[1] = {0};
  appendMinute(e, start, zero, 1, activeHigh);
  return e;
}

static std::vector<dcf77::Frame> minutes(int fromMinute, int count) {
  std::vector<dcf77::Frame> f;
  for (int i = 0; i < count; ++i) f.push_back(frameFor(2027, 7, 1, 13 + (fromMinute + i) / 60, (fromMinute + i) % 60, true));
  return f;
}

static bool hasHit(const Run& r, const dcf77::Frame& f, uint32_t markerMs) {
  for (const Hit& h : r.hits)
    if (h.utc == utcOf(f) && h.markerMs == markerMs) return true;
  return false;
}

static bool hitAt(const Run& r, uint32_t markerMs) {
  for (const Hit& h : r.hits)
    if (h.markerMs == markerMs) return true;
  return false;
}

TEST_CASE("decodeBits round-trips encode") {
  for (const dcf77::Frame& f : {frameFor(2027, 7, 1, 14, 0, true), frameFor(2026, 12, 24, 19, 30, false)}) {
    uint8_t bits[60] = {};
    dcf77::encode(f, bits);
    CHECK(bits[20] == 1);
    dcf77::Frame out{};
    REQUIRE(dcf77::decodeBits(bits, 59, out));
    CHECK(out.year == f.year);
    CHECK(out.month == f.month);
    CHECK(out.day == f.day);
    CHECK(out.weekday == f.weekday);
    CHECK(out.hour == f.hour);
    CHECK(out.minute == f.minute);
    CHECK(out.cest == f.cest);
  }
}

TEST_CASE("decodeBits rejects bad frames") {
  dcf77::Frame out{};
  uint8_t bits[60] = {};
  dcf77::encode(frameFor(2027, 7, 1, 14, 0, true), bits);
  bits[20] = 0;
  CHECK_FALSE(dcf77::decodeBits(bits, 59, out));
  dcf77::encode(frameFor(2027, 7, 1, 14, 0, true), bits);
  bits[17] = bits[18] = 1;
  CHECK_FALSE(dcf77::decodeBits(bits, 59, out));
  dcf77::Frame bad = frameFor(2027, 7, 1, 14, 0, true);
  bad.minute = 60;  // encode() still sets a correct parity bit
  dcf77::encode(bad, bits);
  CHECK_FALSE(dcf77::decodeBits(bits, 59, out));
  dcf77::encode(frameFor(2027, 7, 1, 14, 0, true), bits);
  CHECK_FALSE(dcf77::decodeBits(bits, 58, out));
}

TEST_CASE("decodeBits accepts a leap-second frame with 60 bits") {
  uint8_t bits[60] = {};
  dcf77::encode(frameFor(2027, 7, 1, 2, 0, true, true), bits);
  CHECK(bits[19] == 1);
  dcf77::Frame out{};
  CHECK(dcf77::decodeBits(bits, 60, out));
  bits[59] = 1;
  CHECK_FALSE(dcf77::decodeBits(bits, 60, out));
}

TEST_CASE("clean signal, pulses high: two consecutive frames set the time") {
  const auto f = minutes(58, 4);  // 13:58 .. 14:01
  const Run r = feed(signal(f, true));
  CHECK(hasHit(r, f[2], T0 + 3 * 60000));
  CHECK(hasHit(r, f[3], T0 + 4 * 60000));
  CHECK(r.hits.size() == 2);
  CHECK(r.polarity == 1);
}

TEST_CASE("inverted signal, pulses low: same result") {
  const auto f = minutes(58, 4);
  const Run r = feed(signal(f, false));
  CHECK(hasHit(r, f[2], T0 + 3 * 60000));
  CHECK(hasHit(r, f[3], T0 + 4 * 60000));
  CHECK(r.polarity == 0);
}

TEST_CASE("10 ms spikes in the gaps and dropouts in the pulses are ignored") {
  const auto f = minutes(58, 4);
  Edges clean = signal(f, true), noisy;
  for (size_t i = 0; i < clean.size(); ++i) {
    noisy.push_back(clean[i]);
    if (i + 1 < clean.size()) {
      const uint32_t a = clean[i].first, b = clean[i + 1].first;
      if (clean[i].second) {  // inside a pulse: a 10 ms dropout
        noisy.push_back({a + 50, false});
        noisy.push_back({a + 60, true});
      } else if (b - a > 500) {  // in a gap: a 10 ms spike
        noisy.push_back({a + 400, true});
        noisy.push_back({a + 410, false});
      }
    }
  }
  const Run r = feed(noisy);
  CHECK(hasHit(r, f[2], T0 + 3 * 60000));
  CHECK(hasHit(r, f[3], T0 + 4 * 60000));
}

TEST_CASE("a parity error drops that frame, later frames still set the time") {
  const auto f = minutes(58, 6);
  const Run r = feed(signal(f, true, 2));
  CHECK_FALSE(hitAt(r, T0 + 3 * 60000));
  CHECK_FALSE(hitAt(r, T0 + 4 * 60000));  // needs two good frames in a row again
  CHECK(hasHit(r, f[4], T0 + 5 * 60000));
  CHECK(hasHit(r, f[5], T0 + 6 * 60000));
}

TEST_CASE("frames that are not one minute apart are not trusted") {
  std::vector<dcf77::Frame> f = {frameFor(2027, 7, 1, 13, 58, true), frameFor(2027, 7, 1, 13, 59, true),
                                 frameFor(2027, 7, 1, 14, 5, true), frameFor(2027, 7, 1, 14, 6, true)};
  const Run r = feed(signal(f, true));
  CHECK_FALSE(hitAt(r, T0 + 3 * 60000));
  CHECK(hasHit(r, f[3], T0 + 4 * 60000));
}

TEST_CASE("a leap-second minute with 60 pulses is decoded") {
  std::vector<dcf77::Frame> f = {frameFor(2027, 7, 1, 1, 58, true), frameFor(2027, 7, 1, 1, 59, true, true),
                                 frameFor(2027, 7, 1, 2, 0, true), frameFor(2027, 7, 1, 2, 1, true)};
  const Run r = feed(signal(f, true));
  // frame 1 (60 pulses, 61 s long) ends at T0 + 121000; frame 2 at T0 + 181000
  CHECK(hasHit(r, f[2], T0 + 181000));
  CHECK(hasHit(r, f[3], T0 + 241000));
}
