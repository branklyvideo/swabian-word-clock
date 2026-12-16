#pragma once
// Escape text for a JSON string (quotes, backslashes, control characters and < >; UTF-8 passes through).
#include <stddef.h>

namespace jsonesc {

void escape(const char* in, char* out, size_t outSize);  // always NUL-terminated, never splits an escape

}  // namespace jsonesc
