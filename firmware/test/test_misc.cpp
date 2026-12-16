#include <cstring>
#include <string>

#include "core/eventlog.h"
#include "core/password.h"
#include "core/version.h"
#include "doctest.h"

TEST_CASE("version strings") {
  version::V v{};
  CHECK(version::parse("1.2.3", v));
  CHECK(v.major == 1);
  CHECK(v.minor == 2);
  CHECK(v.patch == 3);
  CHECK(version::parse("v1.2.3\n", v));
  CHECK(version::parse("0.1.0\r\n", v));
  CHECK_FALSE(version::parse("1.2", v));
  CHECK_FALSE(version::parse("1.2.3.4", v));
  CHECK_FALSE(version::parse("", v));
  CHECK_FALSE(version::parse("<!DOCTYPE html>", v));
  CHECK_FALSE(version::parse("1.2.3 beta", v));
  CHECK(version::compare({1, 10, 0}, {1, 9, 9}) > 0);
  CHECK(version::compare({1, 2, 3}, {1, 2, 3}) == 0);
  CHECK(version::compare({0, 1, 0}, {0, 1, 1}) < 0);
}

static uint32_t seqA() { static uint32_t s = 1; return s = s * 1103515245u + 12345u; }
static uint32_t seqB() { static uint32_t s = 7; return s = s * 69069u + 1u; }

TEST_CASE("setup WiFi password: 10 characters without look-alikes") {
  char a[11], b[11];
  password::make(seqA, a);
  password::make(seqB, b);
  CHECK(std::strlen(a) == 10);
  for (const char* c = a; *c; ++c) CHECK(std::strchr("abcdefghjkmnpqrstuvwxyz23456789", *c) != nullptr);
  CHECK(std::string(a) != std::string(b));
}

TEST_CASE("event log keeps the last 50, oldest first") {
  eventlog::Log log;
  for (int i = 0; i < 60; ++i) log.add(i, 1000 + i, ("event " + std::to_string(i)).c_str());
  CHECK(log.size() == 50);
  CHECK(std::string(log.at(0).text) == "event 10");
  CHECK(std::string(log.at(49).text) == "event 59");
  CHECK(log.at(49).uptimeS == 59);
  log.add(61, 0, std::string(100, 'x').c_str());
  CHECK(std::strlen(log.at(49).text) == 47);
}
