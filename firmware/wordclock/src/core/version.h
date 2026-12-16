#pragma once
// "X.Y.Z" (optionally "v" first, whitespace after) and comparison.

namespace version {

struct V {
  int major, minor, patch;
};

bool parse(const char* s, V& out);
int compare(const V& a, const V& b);  // <0, 0, >0

}  // namespace version
