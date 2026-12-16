#pragma once
// The setup page and its /api routes, on port 80 of both WiFis.

namespace web {

void begin();
void loop();
void restart();  // after the WiFi was off

}  // namespace web
