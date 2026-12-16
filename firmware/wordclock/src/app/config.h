#pragma once
// Pins, names, URLs: see docs/superpowers/specs/2026-12-15-firmware-design.md

constexpr int PIN_LED = 5;          // through 74AHCT125 and 330 ohm to DIN
constexpr int PIN_SDA = 6;          // DS3231 0x68, BH1750 0x23
constexpr int PIN_SCL = 7;
constexpr int PIN_DCF = 3;          // DCF77 receiver T
constexpr int PIN_BUTTON = 10;      // to GND
constexpr int PIN_BOARD_LED = 8;    // SuperMini blue LED, active low
constexpr int PIN_DCF_INJECT = 4;   // test build only: synthetic DCF77 out

constexpr const char* AP_SSID = "Wordclock";
constexpr const char* MDNS_HOST = "wordclock";
constexpr const char* REPO_LATEST =
    "https://github.com/Brankly-GH/swabian-word-clock/releases/latest/download/";
