#include "jsonesc.h"

#include <stdio.h>
#include <string.h>

namespace jsonesc {

void escape(const char* in, char* out, size_t outSize) {
  size_t n = 0;
  for (const unsigned char* p = reinterpret_cast<const unsigned char*>(in); *p; ++p) {
    char piece[8];
    if (*p == '"' || *p == '\\') {
      piece[0] = '\\';
      piece[1] = static_cast<char>(*p);
      piece[2] = '\0';
    } else if (*p < 0x20 || *p == '<' || *p == '>') {
      snprintf(piece, sizeof(piece), "\\u%04x", *p);
    } else {
      piece[0] = static_cast<char>(*p);
      piece[1] = '\0';
    }
    const size_t len = strlen(piece);
    if (n + len + 1 > outSize) break;
    memcpy(out + n, piece, len);
    n += len;
  }
  out[n] = '\0';
}

}  // namespace jsonesc
