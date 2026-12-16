#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <sstream>
#include <string>

#include "core/words.h"
#include "doctest.h"

using grid::Key;
using words::KeySet;
using words::Style;

static KeySet setOf(std::initializer_list<Key> keys) {
  KeySet s;
  for (Key k : keys) s.add(k);
  return s;
}

TEST_CASE("7:17 traditional with 'S ISCH") {
  CHECK(words::keysFor(7, 17, Style::Traditional, true) ==
        setOf({grid::SISCH, grid::VIERDL, grid::H8, grid::D1, grid::D2}));
}

TEST_CASE("'S ISCH off drops SISCH only") {
  CHECK(words::keysFor(7, 17, Style::Traditional, false) ==
        setOf({grid::VIERDL, grid::H8, grid::D1, grid::D2}));
}

TEST_CASE("midnight and noon read ZWELFE") {
  CHECK(words::keysFor(23, 55, Style::Traditional, true).has(grid::H0));
  CHECK(words::keysFor(12, 0, Style::Traditional, true).has(grid::H0));
  CHECK(words::keysFor(0, 0, Style::Mixed, true).has(grid::H0));
}

static bool keyByName(const std::string& name, Key& out) {
  for (int k = 0; k < grid::KEY_COUNT; ++k)
    if (name == grid::KEY_NAMES[k]) { out = static_cast<Key>(k); return true; }
  return false;
}

TEST_CASE("every minute matches phrases.py (golden file)") {
  const char* path = std::getenv("WORDS_GOLDEN");
  REQUIRE(path != nullptr);
  std::ifstream in(path);
  REQUIRE(in.good());
  std::string line;
  int lines = 0;
  while (std::getline(in, line)) {
    if (!line.empty() && line.back() == '\r') line.pop_back();
    std::istringstream ls(line);
    std::string style, sisch, hm, name;
    ls >> style >> sisch >> hm;
    KeySet expected;
    while (ls >> name) {
      Key k;
      REQUIRE_MESSAGE(keyByName(name, k), line);
      expected.add(k);
    }
    int h = std::atoi(hm.substr(0, 2).c_str()), m = std::atoi(hm.substr(3, 2).c_str());
    Style st = style == "M" ? Style::Mixed : Style::Traditional;
    CHECK_MESSAGE(words::keysFor(h, m, st, sisch == "1") == expected, line);
    ++lines;
  }
  CHECK(lines == 5760);
}
