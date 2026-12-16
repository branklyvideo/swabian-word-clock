#include "leds.h"

#include <Adafruit_NeoPixel.h>

#include "../app/config.h"

namespace leds {
namespace {

Adafruit_NeoPixel strip(grid::LED_COUNT, PIN_LED, NEO_GRB + NEO_KHZ800);

}  // namespace

bool begin() {
  strip.begin();
  strip.clear();
  strip.show();
  return true;
}

void show(const frame::Rgb* px) {
  for (uint16_t i = 0; i < grid::LED_COUNT; ++i) strip.setPixelColor(i, px[i].r, px[i].g, px[i].b);
  strip.show();
}

}  // namespace leds
