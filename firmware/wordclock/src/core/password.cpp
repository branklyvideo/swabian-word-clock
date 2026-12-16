#include "password.h"

namespace password {

void make(uint32_t (*rng)(), char out[11]) {
  static const char alphabet[] = "abcdefghjkmnpqrstuvwxyz23456789";
  constexpr uint32_t n = sizeof(alphabet) - 1;
  for (int i = 0; i < 10; ++i) out[i] = alphabet[rng() % n];
  out[10] = '\0';
}

}  // namespace password
