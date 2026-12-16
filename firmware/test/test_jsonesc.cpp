#include <string>

#include "core/jsonesc.h"
#include "doctest.h"

static std::string esc(const char* s) {
  char out[128];
  jsonesc::escape(s, out, sizeof(out));
  return out;
}

TEST_CASE("JSON escaping of WiFi names and passwords") {
  CHECK(esc("FRITZ!Box 7590 XY") == "FRITZ!Box 7590 XY");
  CHECK(esc("Test Netz \xC3\xA4\xC3\xB6\xC3\xBC") == "Test Netz \xC3\xA4\xC3\xB6\xC3\xBC");  // UTF-8 passes through
  CHECK(esc("a\"b\\c") == "a\\\"b\\\\c");
  CHECK(esc("tab\there\nnl") == "tab\\u0009here\\u000anl");
  CHECK(esc("<script>") == "\\u003cscript\\u003e");
}

TEST_CASE("JSON escaping never overflows") {
  char out[8];
  jsonesc::escape("\"\"\"\"\"\"\"\"", out, sizeof(out));
  CHECK(std::string(out).size() < 8);
  CHECK(std::string(out) == "\\\"\\\"\\\"");
}
