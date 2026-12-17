# Firmware for the Swabian word clock: design

*2026-12-15. Hardware context: `docs/HANDOFF.md` and
`docs/superpowers/specs/2026-12-12-closed-back-and-stand-design.md`. Time logic reference:
`clock/phrases.py`. LED map: `led_map.json` from `python -m clock build`.*

## Intent

The clock is a gift for the user's mother in Germany. The user sets it up in person at
the handover and then flies home; after that, **nobody is near it who wants to touch
it.** She must never need to press, set or fix anything. The user and their sisters
open a setup page rarely, if ever.

The user's words: *"we should just get the basics right and then it should run by
itself."* This is not an ongoing development project. The firmware has to be correct and
boringly reliable for years, with a safe way to ship a fix if one is ever needed.

**Success:** it shows the right time in natural Swabian from the moment it's plugged in,
switches between winter and summer time by itself, is easy to read day and night, lights
the greeting on her birthday, and never shows a dark or wrong face because of an update or
a lost sync.

## Goals

- Show the time in Swabian words plus corner dots, exactly as `phrases.py` defines it.
- Keep the right time without anyone's help: internet time when her WiFi works, DCF77 as
  the fallback, the DS3231 in between, CET/CEST applied automatically.
- Dim with the room, but stay easy to read at night: she is often up late.
- Light the hidden greeting rose on her birthday.
- An always-on, password-protected setup WiFi with a simple English page.
- Install updates from GitHub releases by itself, once a day, and roll back by itself if
  an update fails.

## Non-goals

- Effects, animations beyond a word fade, colour pickers, themes.
- An app, a cloud service, Home Assistant, MQTT, voice assistants.
- Reaching the clock from outside her home network. Updates come only through GitHub.
- Signed firmware. Updates are trusted through HTTPS to GitHub and the security of the
  branklyvideo account (keep 2FA on).
- Night-off hours. The clock never switches its face off.
- A German setup page. The page is English; the README overview is English and German.

## Anti-goals (failure even if everything "works")

- She ever has to interact with it.
- An update or a crash leaves a dark, frozen or wrong face.
- The clock shows a **confidently wrong time**. If it has no trustworthy time, it shows a
  quiet "needs setup" sign instead (see "No valid time").
- At night it is so dim that she can't read it from the sofa.
- A password, her WiFi password or her birthday ends up in the public repo.
- A setting on the page that a sister could change and break the clock with.

## Constraints

- **Hardware is fixed** (see `HANDOFF.md`): ESP32-C3 SuperMini (4 MB flash, native USB),
  WS2812B RGB strip, 234 LEDs in one chain (230 in 12 serpentine rows + 4 corner dots,
  order and weights from `led_map.json`).
- **Pins:** LED data IO5 (through a 74AHCT125 and 330 Ω), I²C SDA IO6 / SCL IO7 (DS3231
  at 0x68, BH1750 at 0x23), DCF77 signal T on IO3 (receiver always on: P is tied to GND),
  setup button IO10 (to GND; use the internal pull-up). IO4 is free. The SuperMini's blue
  LED is on IO8: keep it off.
- **Power:** 5 V USB-C through 1N5822 diodes, charger ≥ 3 A. LED budget 2.5 A.
- **Toolchain:** Arduino ESP32 core **3.3.8** (installed on the user's PC), board
  `esp32:esp32:nologo_esp32c3_super_mini`, built with **arduino-cli** so it runs from the
  command line and in GitHub Actions; the sketch also opens in the Arduino IDE 2.
  PlatformIO was considered and dropped: it needs a community fork for core 3.x.
- **Public repo:** https://github.com/branklyvideo/swabian-word-clock. No secrets, personal
  details or dates in committed files.
- **DCF77 can't be received in the US.** The decoder is tested with recorded/synthetic
  signals; real reception is checked in Germany.
- **Time:** the firmware has to be ready for a multi-day test run on the assembled clock
  before the handover. **Cut-off: about 5 days before departure.** Whatever isn't finished
  by then ships later by update.
- **One control board only:** the perfboard is built right away with the ESP32-C3,
  DS3231, BH1750, DCF77 receiver and 74AHCT125, and it is the board that goes to Germany.
  There is no separate bench board and no spare ESP32-C3. The perfboard is ready before
  the LEDs; the LED plate gets its strips a few days later.
- **Power while developing:** with LEDs connected, power the clock from its USB-C supply
  and upload over WiFi after the first USB flash. If the PC's USB must power it, keep LED
  patterns small (a development build caps the LEDs at 0.4 A).

## Approaches

| | Approach | Trade-off |
|---|---|---|
| **A (chosen)** | Firmware written for this clock on the Arduino ESP32 core, with small proven libraries; word and LED tables generated from the Python code. | The most code to write (~2,000 lines) and all testing is ours, but every requirement (Swabian logic, DCF77 schedule, safe auto-update, a minimal page) is met exactly, with nothing a sister can break. |
| B | WLED plus a custom "usermod" for the words and DCF77. | LEDs, power cap, NTP, always-on AP and web updates come free, but the page is WLED's (effects, colours, segments: easy to break), there are no automatic GitHub updates without another usermod, and we'd depend on a large codebase we don't control. |
| — | ESPHome (dropped) | Its AP only comes up when home WiFi fails, its page is a generic list of entities, and its main strength, Home Assistant, isn't there. |

The user picked A.

## What she sees

### Words and dots

- Same mapping as `words_for(h, m, style)` in `phrases.py`: 5-minute steps, rounded
  down; minutes 1–4 past the step light corner dots D1..D4; 0:00 and 12:00 read ZWELFE.
- **Phrasing setting:** Traditional (default) or Mixed.
- **’S ISCH setting:** on (default) or off. When off, the SISCH key is simply not lit.
- **Warm white**, mixed from R, G and B. Each LED is scaled by its `weight` from the LED
  map, so cells with two LEDs aren't brighter than cells with one.
- **Changes fade** over about 1 second (crossfade between the old and the new frame).
- The frame is re-sent about once a second even when nothing changes, so a corrupted
  frame (see "Risks") heals itself.

### Birthday

- A birthday setting (day + month, empty = off). On that local date, from 00:00 to 24:00,
  the 13 MSG letters glow **rose** alongside the time.
- The time words keep their warm white. The rose is a fixed colour tuned on the real
  clock (the demo uses `#e0567a` as a starting point).

### No valid time

- Time is "not valid" when the DS3231 reports an oscillator stop (its OSF flag) or a year
  before 2026, and nothing (internet, DCF77, phone) has set it since.
- Then only the four corner dots glow, dimly. As soon as any source sets the time, the
  words appear.

### Brightness

- The BH1750 reads the room light about once a second.
- Two settings: **brightest** and **darkest**, in percent. The clock maps room light to
  brightness between them on a logarithmic scale (very dark room → darkest, bright
  daylight → brightest).
- The default for **darkest** must be easy to read in a dark living room. It's tuned on the
  real clock in the dark; the defaults are fixed in code before the handover.
- Brightness eases toward the target over about 15 seconds, with a small dead band, so a
  lamp switching on doesn't make the clock jump and the light doesn't hunt.
- If the BH1750 stops answering, the clock holds a middle brightness instead of going dark.
- Perceived brightness: apply a gamma curve to the brightness level; the per-LED weights
  stay linear.

### Power cap

- Nothing measures the current; the firmware **estimates** it before sending each frame:
  sum over LEDs of (r·I_r + g·I_g + b·I_b)/255, plus 234 × I_idle, plus the ESP32. If the
  estimate exceeds 2.5 A, the whole frame is scaled down by the same factor.
- I_r, I_g, I_b and I_idle are constants measured once on the bench with the calibration
  patterns (see "Test mode"). Until then, use conservative values (20 mA per channel,
  1 mA idle).
- Expected use is 0.6–1.7 A at full brightness (worst normal minute 30 LED-equivalents,
  43 on her birthday). The cap matters only in test mode and for a bad setting.

## Time keeping

- **The DS3231 holds UTC.** The firmware converts to German time itself:
  CEST from the last Sunday of March 01:00 UTC to the last Sunday of October 01:00 UTC,
  CET otherwise. This is a pure function, unit-tested across transitions.
- **At boot:** read the DS3231, set the system clock, show the time at once. A power cut
  never shows a wrong or blank face for more than the boot time.
- **Sources, in priority order:**
  1. **Internet time (NTP)** when her home WiFi is connected: at boot and every 6 hours.
     Each success writes the DS3231.
  2. **DCF77**, only when no source has succeeded for 24 hours (internet, DCF77 or
     phone). Then the clock tries at night first, and by day if the night fails (below).
  3. **"Set time from this phone"** on the setup page: the phone's clock is sent to the
     clock and written to the DS3231.
- With her WiFi working, the DCF77 window therefore normally never runs, and the setup
  WiFi never goes off.

### DCF77

- **Night window: 02:00–04:00 local time.** The clock switches its WiFi off completely
  (setup WiFi and home WiFi) to keep the radio quiet, keeps showing the time, and listens.
  It ends the window early as soon as it has a good time and turns the WiFi back on.
- **Daytime retries,** only if the night window failed: two tries of 10 minutes, at about
  11:00 and 16:00, with the WiFi off during each. Then wait for the next night.
- **Decoding:** sample the T pin, measure pulse lengths (≈100 ms = 0, ≈200 ms = 1, a
  missing pulse at second 59 marks the minute). Check the three parity bits and the
  ranges. Accept a time only when **two consecutive frames** agree (the second exactly one
  minute after the first). The frame gives German local time with its CET/CEST bits;
  convert it to UTC before writing the DS3231.
- **Polarity auto-detect:** the receiver's output may be inverted. Measure both levels and
  pick the one whose pulses come once a second at ≈100/200 ms.
- Handle the leap-second announcement (a 61st second) without rejecting the frame.
- **When the clock has no valid time and no internet time** (the schedule above can't be
  computed): it alternates **10 minutes listening** (WiFi off) and **20 minutes with the
  WiFi on**, until any source sets the time. Then the normal schedule applies.
- **A phone on the setup WiFi always wins:** the clock never switches the WiFi off while a
  phone is connected to `Wordclock`. A window that would start then is postponed until the
  phone leaves; a night window that can't start before 04:00 is skipped for that night.

## WiFi

- **Setup WiFi, always on:** network name `Wordclock`, WPA2. The password is **generated
  randomly at the first start** (10 characters, no look-alike characters), stored in flash,
  printed on the USB serial console at every boot and shown on the setup page. The user
  prints it on the label. It survives a factory reset, so the label stays valid.
- **Captive portal:** a phone joining `Wordclock` is redirected to the setup page.
- **Home WiFi (optional):** chosen on the setup page. When connected, the page is also at
  `http://wordclock.local` and at its IP (shown on the page and visible in her router).
- AP and home WiFi run together. If the home WiFi is down, reconnect attempts back off
  (e.g. every 5 minutes) so the scanning doesn't keep kicking phones off the setup WiFi.
- The only times the WiFi goes off are the DCF77 windows above, and never while a phone is
  connected to the setup WiFi.
- **No login on the page** beyond the setup WiFi password. On her home network, anyone in
  her home can open it; that's accepted.

## Setup page

English, one page, works on a phone. A sketch:

```
 Swabian Word Clock                                v1.0.0
 ─────────────────────────────────────────────────────────
 Now        21:37 CET   set by internet time, 2 h ago
 Home WiFi  connected, 192.168.x.x       Room light 42 lux → 61 %
 [ Set time from this phone ]

 Display
   Phrasing     (•) Traditional   ( ) Mixed
   ’S ISCH      [x] lit
   Warmth       warmer ───●────── cooler
   Brightest    ──────────●─  90 %
   Darkest      ───●────────  25 %     (the clock previews while you drag)
   Birthday     [ day ▾ ] [ month ▾ ]   (empty = off)
   [ Save ]

 Home WiFi    [ choose network ▾ ] [ password ] [ Join ]   [ Forget ]
 Updates      [x] install automatically   last check 14:12: up to date
              [ Check now ]   [ Upload firmware file… ]
 Test         [ Words one by one ] [ Greeting ] [ Current test ] [ Stop ]
 Log ▸        last 50 events
 Setup WiFi password: ••••••••  [ show ]
```

- Settings take effect at once and are stored in flash (Preferences/NVS).
- Only the settings above exist. No setting can make the face go dark (darkest has a floor
  that still shows the words).

## Updates

- **Releases:** pushing a tag `vX.Y.Z` makes GitHub Actions run the tests, build with
  arduino-cli, and publish a release with `firmware.bin` and `version.txt`.
- **Daily check** (if "install automatically" is on, which is the default, and home WiFi is
  connected): once a day at a random minute between 13:00 and 17:00 local, fetch
  `https://github.com/branklyvideo/swabian-word-clock/releases/latest/download/version.txt`
  (follows GitHub's redirect; HTTPS checked with the core's certificate bundle). If it's
  newer than the running version and not on the "bad version" list, download
  `firmware.bin` from the same path into the other app slot and restart.
- **Rollback:** the new version starts in "pending" state (the core's
  `verifyRollbackLater()`). It marks itself valid after **10 minutes** of normal running
  (main loop alive, time shown). If it crashes or restarts before that, the bootloader
  returns to the previous version. The previous version notices the rollback, records that
  version as bad, and never installs it again. Home WiFi being down doesn't count as a
  failure.
- **Manual paths:** "Check now", and "Upload firmware file" on the page (for a sister or the
  user with a `.bin`), plus USB flashing.
- **Partition layout:** `min_spiffs` (two 1.9 MB app slots). The layout can only be
  changed over USB, so it is set right at the first flash and never changed.
- **Releasing a fix later:** test the build on hardware first, then publish. A published
  release reaches her clock within a day. For testing in the US after the handover, the
  firmware has a **test-piece variant** (a build flag that swaps in the 12-LED table from
  `test_led_map.json`), built locally only, never released; everything except the word
  layout behaves the same. It needs a bare ESP32-C3 SuperMini on the test piece (a few
  dollars, optional, bought when needed). Without it, the rollback is the safety net.

## Setup button (IO10, cover off)

- Hold 3 s: restart.
- Hold 10 s: factory reset: forget home WiFi and all settings, keep the setup WiFi
  password. The face acknowledges with a short flash of the corner dots.

## Test mode and calibration

- **Words one by one:** each key lit for 2 s in turn, then the greeting.
- **Greeting:** shows the birthday greeting now (to show her the surprise).
- **Current test:** 10 LEDs full red, then full green, then full blue, then all dark, a
  few seconds each, with the power cap off for those 10 LEDs. The user notes the meter
  readings and the per-channel constants go into the code.
- Test mode ends by itself after 5 minutes.

## Diagnostics

- The page shows: version, time and when/how it was last set, home WiFi state and IP,
  room light and brightness, last update check and result, restart count and last reset
  reason.
- A log of the last 50 events in RAM (syncs, DCF77 attempts, update checks, rollbacks,
  WiFi changes), plus counters that survive restarts in flash.
- USB serial prints the same events.

## Code structure

Pure logic, with no Arduino dependencies, in plain C++ headers/sources, so it can be
unit-tested on a PC:

| Module | Does |
|---|---|
| `words` | time + phrasing + ’S ISCH setting → set of lit keys |
| `germantime` | UTC ↔ German local time, DST rules |
| `dcf77` | pulse stream → decoded frames → validated UTC time; polarity detection |
| `frame` | lit keys + birthday + warmth + brightness + weights → per-LED RGB; crossfade; power cap |
| `brightness` | lux → target, easing, dead band |
| `schedule` | when to run NTP, DCF77 windows, the daily update check |
| `version` | parse and compare `X.Y.Z` |

Hardware and network glue, thin, on the Arduino core: LED output, DS3231 and BH1750
drivers (small own drivers or RTClib/BH1750 libraries), DCF77 pin sampling, WiFi/AP,
captive portal (DNSServer), mDNS, WebServer page, Preferences, HTTPS update, rollback hooks.

**Generated tables:** `python -m clock firmware` writes one C++ header with the key → LED
indices and weights (from `led_map.json`) and the 5-minute phrase table (from
`phrases.py`). The header is committed; a pytest fails if it differs from what the
generator would produce now, so the grid keeps a single source of truth.

## Tests

- **Python:** the generated header is up to date.
- **C++ on the PC:** a golden file generated from `phrases.py` lists the keys for every
  minute of the day × both phrasings × ’S ISCH on/off; the C++ `words` module must match
  all of it. Plus German time across DST transitions (2026–2030), the DCF77 decoder on
  synthetic pulse trains (clean, noisy, inverted, missing pulses, bad parity, leap
  second, minute marker), brightness easing, power cap, version compare and the
  schedule. Locally compiled with a host compiler installed into the project's venv (e.g.
  the `ziglang` pip package, since the PC has no C++ compiler); in CI with g++.
- **On the device:**
  - DCF77 end to end without radio: a test build outputs a synthetic DCF77 signal on
    IO4, jumpered to IO3.
  - LED soak: 1 hour of fades with the setup WiFi busy (page reloads, a phone
    connected), watching for flicker or wrong colours.
  - Update and rollback: install a good release from GitHub; then a deliberately crashing
    build must roll back by itself and be marked bad.
  - DST: set a fake time just before each transition and watch the words.
  - A multi-day run on the assembled clock before the handover.
- **In Germany:** DCF77 reception (force a window from the page's log/test area), the home
  WiFi join, the label.

## Order of work

Matched to the hardware: nothing is built yet; the perfboard comes first, the LEDs a few
days later.

1. **On the PC, no hardware:** the table generator, the pure-logic modules and their host
   tests (words, German time, DCF77 decoder, frame/power cap, brightness, schedule,
   version), and the GitHub Actions build.
2. **On the perfboard, no LEDs:** USB serial, DS3231 and BH1750, the button, setup WiFi
   with captive portal and page, set time from phone, home WiFi and internet time, WiFi
   uploads, the GitHub update with rollback. Range test for the setup WiFi.
3. **With the LEDs wired:** the LED library soak test, the display with fades, brightness
   and the power cap, the current test and calibration, tuning warm white, rose and the
   darkest default in a dark room.
4. **Birthday and test mode.**
5. **DCF77 on the device:** the IO4 → IO3 injection test (with the receiver's T line
   unplugged at J4). Real reception in Germany.
6. **Multi-day run** on the assembled clock from the cut-off.

The LED output sits behind a thin interface so the library can be swapped if the soak
test in step 3 fails.

## Risks to retire first

1. **LED glitches with WiFi on the ESP32-C3.** Its RMT peripheral has no DMA; WiFi
   interrupts can corrupt WS2812 timing. Pick the LED library (Adafruit NeoPixel,
   FastLED or NeoPixelBus) by the soak test above, as soon as the strips are wired. The
   1-second re-send limits the damage of any glitch.
2. **SuperMini WiFi.** Many boards only work reliably with reduced transmit power.
   Measure the setup WiFi's range at the bench and pick the TX power.
3. **App size.** WiFi + HTTPS + web server must fit a 1.9 MB slot with room to grow.
4. **DCF77** can only be fully proven in Germany; the clock must be fully usable
   without it.

## Decided by the user

- Approach A, firmware on the Arduino core.
- Updates come from GitHub releases; the clock checks once a day and installs by itself.
- The clock joins her home WiFi at the handover.
- Not an active project: basics right, then it runs by itself.
- English setup page and repo; README overview in English and German.
- Probably in the living room; she is often up late; dim with the room but stay easy to
  read; no night-off.
- One control board: the perfboard, built right away; LEDs wired a few days later.
- The settings list as proposed (brightest/darkest, warmth, phrasing, ’S ISCH, birthday,
  test mode, random setup WiFi password, corner dots when there's no valid time).
- From earlier sessions: setup WiFi always on with a label; DCF77 with night window and day
  retries and polarity auto-detect; DS3231 in UTC with CET/CEST; 2.5 A cap; birthday in
  rose; button as backup only; OTA.

## Calls made by Claude (please check)

- **Internet time first, DCF77 only after 24 h without any sync.** The earlier spec had
  DCF77 every night. With her WiFi this keeps the setup WiFi on all the time and the DS3231
  drifts only about a minute a year.
- arduino-cli instead of PlatformIO.
- Setup WiFi name `Wordclock`, page at `wordclock.local`, no extra page login.
- Daily update check at a random time between 13:00 and 17:00; 10 minutes to prove a new
  version; rolled-back versions are never retried.
- Daytime DCF77 retries: two 10-minute tries at about 11:00 and 16:00.
- Button: 3 s restart, 10 s factory reset (keeps the setup WiFi password).
- `min_spiffs` partition layout.
- Brightness eases over ~15 s; test mode ends itself after 5 minutes.
- No valid time and no internet: DCF77 in cycles of 10 minutes listening, 20 minutes WiFi
  on. A phone connected to the setup WiFi always postpones a DCF77 window.
- A local-only test-piece build variant for testing fixes after the handover (needs a
  bare ESP32-C3 if ever used).
- Cut-off about 5 days before departure; build order as in "Order of work", DCF77 last.
- A development build caps the LEDs at 0.4 A for when the PC's USB powers the clock.

## Left to the builder

- The LED library (by the soak test), the WiFi TX power (by the range test).
- Exact colour values for warm white across the warmth range, and the rose; the brightness
  curve constants and the defaults (tuned on the real clock).
- Page layout and styling within the sketch above; how settings are posted.
- Own small drivers vs libraries for the DS3231 and BH1750.
- How the golden file and host tests are organised; which host compiler.
- GitHub Actions details.
- Exact log format and which counters survive restarts.
