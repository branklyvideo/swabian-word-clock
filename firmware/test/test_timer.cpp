#include "core/timer.h"
#include "doctest.h"

TEST_CASE("a window that was never started is off at every uptime, including past 2^31 ms") {
  timer::Window w;
  for (uint32_t ms : {0u, 1000u, 0x7FFFFFFFu, 0x80000000u, 0xC0000000u, 0xFFFFFFFFu}) CHECK_FALSE(w.on(ms));
}

TEST_CASE("a window is on for its duration, then off") {
  timer::Window w;
  w.start(5000, 2000);
  CHECK(w.on(5000));
  CHECK(w.on(6999));
  CHECK_FALSE(w.on(7000));
  CHECK_FALSE(w.on(0x90000000u));  // and stays off for the rest of the uptime
}

TEST_CASE("windows across the 2^31 and 2^32 ms boundaries") {
  timer::Window w;
  w.start(0x7FFFFF00u, 10000);
  CHECK(w.on(0x80000100u));
  CHECK_FALSE(w.on(0x80002800u));
  w.start(0xFFFFFF00u, 10000);  // millis() wraps during the window
  CHECK(w.on(0x00000100u));
  CHECK_FALSE(w.on(0x00002800u));
}
