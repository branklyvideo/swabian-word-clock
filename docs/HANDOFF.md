# Handoff: Swabian word clock

*Last updated 2026-12-26. Read this first in a new session.*

## Start here (2026-12-26, evening)

**Where things stand**
- Firmware: written, PC-tested (`pytest`, 143 tests incl. C++ host tests and the perfboard checks), on GitHub (`branklyvideo/swabian-word-clock`, `main`). Not yet run on the finished hardware. Version 0.1.0; v1.0.0 gets released at the cut-off (about 5 days before the flight).
- Hardware-test build exists: `fw.py compile --hwtest` (LED walk, rows R/G/B, all white, words, corner dots; serial report of I2C, DS3231, BH1750, DCF77 pin, button). Checklist section 0. It ran on the bare ESP32 (COM7 on the user's PC) on 2026-12-25.
- **New perfboard layout (2026-12-26)**, for the new board the user is building: every wire runs straight along a row or column, screw terminals, J1 and J3 merged. Spec `docs/superpowers/specs/2026-12-26-perfboard-relayout-design.md`, plan `docs/superpowers/plans/2026-12-26-perfboard-relayout.md`. **The user hasn't seen the new drawing yet** (they were away and said "just do all"): show `docs/perfboard/perfboard.png` first and ask whether it suits them before they solder.
- LED plate: strips soldered by the user; not yet confirmed working (the first board couldn't drive them).
- Printed: face, LED plate. To print: `cover.3mf`, `spacers.3mf`, `foot.3mf` (all ready).

**The new board in short**
- One model, `clock/perfboard.py`, holds every part, pin and wire; `clock/perfboard_check.py` checks the wiring rules (straight wires, at most one bend per insulated wire, no bare wires crossing, every net connected, no part overlapping a mounting hole). `tests/test_perfboard.py` ties it to `config.h`, the guide, the stickers and the cover guide.
  - `python -m clock.perfboard describe`: the board, 1-based as in the guide.
  - `python -m clock.perfboard write`: rewrites the board data in the guide and the board-map sticker; `docs/cover/cover_data.py` does the cover guide; `docs/perfboard/perfboard.py` draws the PNG.
- **Pins changed:** LED data **IO4** (was IO5, which saw 5 V on the first board), SDA IO6, SCL IO7, DCF77 **IO0** (was IO3), button **IO1** (was IO10). The DCF77 injection test pin is now IO3 (jumper IO3 to IO0).
- **Terminals:** J1 5.08 mm (5V, GND): the spliced USB-C leads and the runners, two wires per screw. J2 2.54 mm (DATA, GND). J4, J5, J6 2.54 mm, 4 pins each, along the bottom. J3 is gone.
- The 74AHCT125 lies sideways, notch towards the SuperMini; gate 1 drives the LEDs. C2 100 nF (optional) sits across its VCC and 1OE (GND).
- One insulated 3.3 V wire to J5 hops over the ESP's GND line (dashed ring on the drawings); two I²C terminals fed from one side can't avoid one crossing.

**Next task**
- Show the user the new drawing and get their OK (or changes: edit `clock/perfboard.py`, run the tests, then `write`, `cover_data.py`, `perfboard.py` and the PDFs).
- Then help the user through the bench checklist (`docs/firmware-bench-checklist.md`), from section 0. Flash the `--hwtest` build first (it was the last one built).

**How PDFs are made**: serve the folder (`python -m http.server 87xx --bind 127.0.0.1`), then
`"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --no-pdf-header-footer --run-all-compositor-stages-before-draw --virtual-time-budget=8000 --user-data-dir=<scratch> --print-to-pdf=<out.pdf> <url>`. The pages carry their own print CSS (Letter for guides, 4 x 6 in for stickers). Playwright can preview them (file:// is blocked; use the local server).

**Bench guides and stickers** (all in the repo, linked from the README)
| What | Source | Print | Page |
|---|---|---|---|
| Perfboard guide (steps, drawing, terminal wiring diagrams) | `docs/perfboard/assembly.html` (`python -m clock.perfboard write`) | `assembly.pdf` (6 p.) | https://claude.ai/artifact/DCYmWKjTssibzKWFHL7m5d (public) |
| LED plate guide | `docs/ledplate/assembly.html` (`plate_data.py`) | `assembly.pdf` (5 p.) | https://claude.ai/artifact/SdgQYuT5VNZm2haWHfjknT |
| Cover guide | `docs/cover/assembly.html` (`cover_data.py`) | `assembly.pdf` (4 p.) | https://claude.ai/artifact/D9Hcu1zSprhnHMAf6E1YVs |
| Service stickers (terminals, service notes) | `docs/sticker/sticker.html` | `sticker.pdf` (4 x 6 in, black only, cut in half) | |
| Board map stickers (component side, solder side) | `docs/sticker/perfboard-sticker.html` | `perfboard-sticker.pdf` | |

The user has a shipping-label printer (4 x 6 in, black only): stickers must not rely on colour.

**Open questions for the user**
- Does the new board layout suit them (they haven't seen it yet)?
- The DS3231 low-battery hint on the setup page (offered, not answered).

**Facts settled in this session** (2026-12-15 to 12-26)
- LED chain: data enters at the top: row 1 at the top left (DCF77 side), rows snake down, row 12 ends bottom left; the corner dots come last: D4 bottom left, D3, D2, D1 top left (LEDs 231-234).
- C1 is the bulk capacitor for the LEDs (polarised electrolytic is right); not a decoupling cap.
- DS3231: holds UTC, keeps time on its CR2032 only during power cuts; set once (phone, internet time or DCF77), has no battery-level register (only the oscillator-stop flag).
- The setup button is optional (restart, factory reset only).
- J2 carries only DATA and GND; the runners feed every row.
- The user has screw terminals in both 2.54 mm and 5.08 mm (3.5 mm doesn't fit perfboard).

## The project

- **What:** a Swabian-dialect word clock, a gift for the user's mother in Germany.
- **Deadline:** the handover in Germany, on a fixed date; the user sets it up there in person. The user builds it in the US.
- **Next session's job:** see "Start here" above.
- **Specs:**
  - [`docs/2026-12-07-swabian-word-clock-design.md`](2026-12-07-swabian-word-clock-design.md): the original spec, partly stale (see "Stale docs")
  - [`docs/superpowers/specs/2026-12-12-closed-back-and-stand-design.md`](superpowers/specs/2026-12-12-closed-back-and-stand-design.md): the closed back, the foot and two USB-C inputs. Its firmware requirements are in point 9.
  - [`docs/superpowers/specs/2026-12-15-firmware-design.md`](superpowers/specs/2026-12-15-firmware-design.md): **the firmware** (approved).
- **Plans:** [`docs/superpowers/plans/2026-12-07-case-and-front.md`](superpowers/plans/2026-12-07-case-and-front.md) and [`…/2026-12-12-closed-back-and-stand.md`](superpowers/plans/2026-12-12-closed-back-and-stand.md). Both are done.
- **Git:** `main` is pushed to the **public** repo https://github.com/branklyvideo/swabian-word-clock (gh account branklyvideo; commits use its no-reply address). The repo uses SHA-1 object IDs. Before the first push, the history was rewritten once to remove personal details. Old copies of `.git` are kept outside the repo (`../word-clock-schwabisch-sha1-git-backup`, `../word-clock-schwabisch-sha256-git-backup`); never push them. An earlier public repo, Brankly-GH/swabian-word-clock, holds an older copy of the history and can be deleted.
- **Public repo:** keep personal details out of committed files: no home location, travel dates or private email addresses.

## Perfboard correction (2026-12-26)

The first perfboard layout had the SuperMini's pin columns mirrored: its labels are printed on the underside, and it sits chip side up. Seen from above, IO5..IO21 are on the LEFT (column 3) and 5V, GND, 3V3, IO4..IO0 on the RIGHT (column 9). The user's first board was built mirrored (5 V on IO5, GND on IO6, 3.3 V on IO7 while powered); a new board is being built. The guide, `perfboard.png`, the board map sticker and their PDFs now show the corrected layout: 5 V down column 9, 3.3 V from the 3V3 pin down column 10, the ESP's GND by its own insulated wire to the GND row, signals from the left column. Superseded the same day by the straight-wire layout (see "Start here"), which no longer uses IO5.

## Firmware (written 2026-12-16)

- **Build:** `.venv/Scripts/python firmware/tools/fw.py compile` (arduino-cli in `.tools/arduino-cli/`, core 3.3.8, Adafruit NeoPixel 1.15.5). The app is ~1.3 MB, which is why the flash layout is `min_spiffs` (two 1.9 MB slots, `firmware/wordclock/partitions.csv`).
- **CI:** GitHub Actions (`.github/workflows/firmware.yml`) runs the firmware, phrase, layout and LED tests and compiles the firmware on every push; a `v*` tag publishes a release. The geometry tests need the Windows font Bahnschrift, so they run on the PC only. `requirements.txt` is pinned (manifold3d 4.0 broke the generator).
- **Tests:** `.venv/Scripts/python -m pytest -q` also compiles and runs the C++ tests of `firmware/wordclock/src/core/` with the `ziglang` pip package (the PC has no other C++ compiler).
- **Layout:** `src/core/` pure logic (tested), `src/hw/` drivers and network, `src/app/app.cpp` wiring, `src/app/page_html.h` the setup page. Generated tables: `python -m clock firmware`.
- **Placeholders to tune on the clock** (bench checklist section 7): `tuning::POWER`, `WARMEST`, `COOLEST`, `ROSE` in `src/core/tuning.h`; `darkestPct` in `src/core/settings.h`; `WIFI_TX_POWER` in `src/app/config.h` (starts at 8.5 dBm).
- **LED library:** Adafruit NeoPixel until the soak test (checklist section 5) says otherwise; only `src/hw/leds.cpp` knows it.
- **Decisions made while building** (2026-12-16):
  - Time without a valid DS3231 time: 20 minutes setup WiFi, then 10 minutes DCF77 listening, repeating; never listening while the home WiFi is up.
  - A good DS3231 read sets the system clock; 3 failed reads in a row before "not answering"; single failures fall back to the system clock.
  - Updates: "pending" is written only after a complete download or upload, so an interrupted download is retried; a restart during the 10-minute trial blacklists that version. A 60 s loop watchdog (fed during downloads) restarts a hung version, which rolls it back.
  - Development cap = dark base + 400 mA. Current-test phases 10 s. Setup WiFi starts at 8.5 dBm.
- **Deferred minors from the final review:** brightness eases in 1 s steps (may stair-step at low levels); "Check now" restarts before the page gets its reply; `/api/preview` accepts 0 %; the watchdog is armed at the end of `begin()`; the setup password is drawn before the radio is on (pseudo-random); POST routes accept cross-site posts from pages opened on her network; `fw.py upload` sends whatever variant was built last; the DCF77 planner's day window can stretch at the 49.7-day `millis()` wrap; the DCF77 interrupt stays attached when not listening.

## Pages (claude.ai artifacts, private to the user)

| Page | What it shows |
|---|---|
| https://claude.ai/artifact/13gVDnoPTc4HYNaAeDuuxq | **Demo**: the grid, a time slider, "Play the day", the phrasing switch and the birthday greeting. Local copy in `demo/index.html`. |
| https://claude.ai/artifact/SdjRo8jsweNAj4pLpxYKAZ | **3D: old vs new case**, from the real print geometry: standing/hanging, see inside, lit letters. Sources are in `docs/experiments/render3d/`. |
| https://claude.ai/artifact/PTRoDBDJFNJEZxDM4DFZeR | **Wiring options.** The left panel is a single power line on one side; the right panel feeds both ends. **The final choice is neither exactly:** see "Power wiring" below. Source: `docs/experiments/render3d/wiring.html`. |
| https://claude.ai/artifact/KUgqvMKUu6s7yyo4iyJReF | Measuring sheet for the USB-C board. Done. |
| https://claude.ai/artifact/D9Hcu1zSprhnHMAf6E1YVs | **Cover assembly**: 10 steps (print and check, diodes, back USB-C board, perfboard with USB to the top and J1, J2 at the right, DS3231 spot above the perfboard, J1 power from both boards, cables to the plate, label, closing, hanging or standing). Source: `docs/cover/assembly.html`; `docs/cover/cover_data.py` refreshes its data. |
| https://claude.ai/artifact/SdgQYuT5VNZm2haWHfjknT | **LED plate assembly**: 11 steps (cut list, leads, data jumpers, runners and taps, corner dots, first light, seal, mounting) with a plate drawing from the generator's data. Source: `docs/ledplate/assembly.html`; `docs/ledplate/plate_data.py` refreshes its data. J2's 5 V wire stays unused there: the runners feed every row. |
| https://claude.ai/artifact/DCYmWKjTssibzKWFHL7m5d | **Perfboard assembly**: 12 steps with a drawing that highlights each step and flips to the solder side. All wiring goes on the solder side (the header pins fill their holes). Source: `docs/perfboard/assembly.html`. The setup button is optional (restart and factory reset only). |

## Print status (2026-12-15)

| File | Status |
|---|---|
| `face.3mf` | Print started 2026-12-14 (2 days) |
| `backplate.3mf` | **Printing** since 2026-12-15 (14 h) |
| `spacers.3mf`, `foot.3mf` | Ready to print |
| `cover.3mf` | **Ready to print** (2026-12-16): the perfboard posts now match the measured board, 70 × 50 mm with holes 66 × 44 mm apart (`cover3d.PERF_HOLES`). |

Checks suggested for the back plate:
- the strip drops in between the rails without force
- the AWG 18 power wire sits in the side grooves
- the plate sits flat on the face's walls
- test one M3 × 10 in a post; if the pilot hole is too tight or loose, change `Dims.pilot_d` (2.6)

## How the code works

Python generator in `clock/`, venv in `.venv` (Windows, Python 3.12).

```
.venv/Scripts/python -m pytest -q        # 107 tests, all passing
.venv/Scripts/python -m clock build      # writes everything into out/ (git-ignored)
```

| Module | Role |
|---|---|
| `layout.py` | The 13 × 12 letter grid: the single source of truth. |
| `phrases.py` | `words_for(h, m, style)`: the time logic, and **the reference for the firmware**. Styles: traditional "schwaebisch" and "mixed". |
| `dims.py` | Every measurement (`Dims`), and the posts (`POSTS` and `INNER_POSTS`, 15 in total). |
| `leds.py` | LED positions, the serpentine chain, `led_map.json`, and `TEST_REGION`. |
| `glyphs.py`, `face2d.py`, `case3d.py` | Letters, chamber walls and notches, the 3D face and case. Also `_to_trimesh_exact` (see the gotchas). |
| `backplate.py`, `backplate3d.py` | LED plate: the shared layout and laser SVG, and the printable plate (rails, runner grooves, countersinks). |
| `cover3d.py` | Back cover, and `spacers_body`. |
| `foot3d.py` | Table foot. |
| `export3mf.py` | PrusaSlicer multi-part 3MF writer. |
| `preview.py` | PNG previews. |
| `__main__.py` | The build command. |

**Build options:** `--face-t`, `--diffuser`, `--strip-w`, `--notch-h`, `--depth`, `--black-tool`, `--white-tool`.

**Gotchas:**
- **trimesh's vertex welding can open a closed body.** `_to_trimesh` (process=True) welds near-coincident vertices where a countersink cone meets a hole, and that tears the mesh open. The LED plate, the cover and the spacers therefore use `_to_trimesh_exact`, which skips the welding. The face still uses `_to_trimesh`, so the face file stays byte-identical.
- **Coplanar faces from separate extrusions can also break watertightness.** Merge the profiles in 2D (shapely) before extruding, as the foot does.
- **Coordinates:** everything is built in face coordinates (front view, x right, y down, z back from the face). The LED plate and the cover are then turned over their x axis for printing.

## Decisions (all confirmed by the user)

- **Grid and phrasing:** a letter grid with 4 corner minute dots. Traditional Swabian phrasing, with "mixed" as a setting. Hidden **ALLES GUTE MAMA** across rows 9–11 glows rose on her birthday.
- **Spellings: final** (2026-12-12): the grid as it is.
  - 7:40 says "zehn nach halber achde". The alternative, "fenf vor dreivierdl", would clash with Mixed's "vierdl vor".
  - Lighting ’S ISCH or not could be a firmware option.
- **Materials:** everything in **PETG**; the user never uses PLA. Letters are **clear PETG on tool 1**, black on tool 2. Never white letters: 2.2 mm of white lets no light through.
- **Face:** 2.2 mm black face plus a 0.4 mm clear backing behind each cell (sample 9). This closed the light-leak pinholes; see `docs/experiments/` for the investigation. The user's slicer profile: "0.20mm STRUCTURAL @XLIS 0.4" with "OVERTURE PETG 1.75" (extrusion multiplier 0.9, overlap 15%).
- **Case:** 350 × 350 mm, 25 mm cell pitch, 25 mm chambers, 3 mm LED plate, **30 mm electronics bay**, 3 mm back cover. That makes 60.2 mm of walls and 63.2 mm in all.
- **Posts and screws: no heat-set inserts.** M3 screws self-tap into Ø2.6 × 12 mm pilot holes in 15 posts.
  - 8 of the posts sit on row lines between letters; their shadow falls on black face.
  - **LED plate:** 9 × M3 × 10 into the posts.
  - **Cover:** 6 separate printed **spacers** (Ø9 × 30), at the 4 margin posts and at (62.5, 175) and (287.5, 175).
    - Each spacer is screwed onto the back of the LED plate from its LED side **before** the plate goes on, and the cover onto them from outside: 12 × countersunk M3 × 8 (DIN 965) in all.
    - Both the plate and the cover have 90° countersinks there, so the heads are flush and the clock hangs flat.
- **Hanging or standing:**
  - **Hanging:** keyholes in the cover, 120 mm apart. The wall screws stick out about 7 mm, with shank ≤ 4.2 mm and head ≤ 7.5 mm.
  - **Standing:** a screw-on foot (2 × M3 × 12 into the cover's bosses) leans the clock back 15°. It needs about 15 cm of depth.
  - The cover fits rotated by 180° too; the keyholes must be at the top.
- **LED strip:** BTF-LIGHTING WS2812B "ECO", **RGB** (not RGBW), 5 V, **60/m**, bare IP30 with a black PCB, 10.07 mm wide (`strip_w` 10). The pitch was checked as 16.7 mm.
  - The LED plate has raised rails along each strip, with gaps at the LED centres.
  - 3 LEDs serve every 2 letters, and some LEDs stay off near walls. That's by design.
- **Power wiring** (2026-12-13, the user's idea):
  - **two power runners** (AWG 18; the user's wire has a 1 mm copper core) lie in grooves along the side channels on the LED side of the plate: **5 V on the left, GND on the right**
  - each row is tapped with one thin wire per side through the wall notch, which keeps the voltage along every row even
  - only data runs between rows
  - both runners go down through the bottom wire holes to J1 (two wires per screw with the USB-C leads)
- **USB-C:** two **"lonely binary"** boards (24.2 × 19.2 mm, holes 16 mm apart, 5.0 mm behind the socket front, 4.8 mm from the board's underside to the socket top).
  - **Bottom board:** flat on the back of the LED plate, M3 × 8 + nuts at (167, 342) and (183, 342). Its socket sits in the bottom-wall opening, centred at x 175. It's used for hanging.
  - **Back board:** on a ledge in the cover, with its socket centred 55 mm above the bottom edge. It's used for standing.
  - **Diodes:** each board feeds the 5 V bus through its own 1N5822, so both can be plugged in at once.
  - The firmware caps the LEDs at 2.5 A.
- **Electronics placement:**
  - **Perfboard** (`docs/perfboard/perfboard.png`): an **ESP32-C3 SuperMini** (confirmed) with the 74AHCT125, the setup button and screw terminals J1, J2, J4, J5, J6, on 4 posts inside the cover.
  - **DS3231:** foam tape on the cover.
  - **BH1750:** glued behind the Ø6 hole in the **top** wall (x 260).
  - **DCF77:** the DCF-1060N-03A on zip ties in the top margin of the LED plate.
  - **Cables:** in screw terminals, with about 20 cm of slack.
- **Pins:**
  - LED data **IO4**, then 74AHCT125 gate 1, then 330 Ω, then DIN (changed 2026-12-26 with the new layout)
  - I²C on **IO6 (SDA) / IO7 (SCL)**
  - DCF77 T on **IO0**
  - button on **IO1**
  - DS3231, BH1750 and DCF77 run on 3.3 V; the strips and the 74AHCT125 on 5 V

## Hardware still to buy or check

- **Screws:**
  - 9 × M3 × 10
  - 12 × M3 × 8 countersunk (DIN 965)
  - 2 × M3 × 12
  - 4 × M3 × 8 + 4 nuts for the USB-C boards
  - 4 × M2 × 6 self-tapping for the perfboard (the holes are only 6.5 mm deep)
- **Electronics:** 2 × 1N5822 diodes, and a second lonely binary board
- **Small parts:**
  - 3 small zip ties for the DCF77
  - 2 wall screws with plugs
  - foam tape, hot glue
  - thin wire (≤ 0.9 mm outer diameter) for the taps and data

## The firmware: original requirement list

*Superseded by the firmware design (see the top); kept as the original requirement list.* It must cover:
- **LEDs:**
  - the ESP32-C3 drives the RGB strip from `led_map.json` (indices and brightness weights)
  - warm white is mixed from R, G and B
- **Time display:** the phrase logic from `phrases.py`, plus the corner dots.
- **Brightness:**
  - auto-dim from the BH1750
  - a 2.5 A power cap
- **Time keeping:** the DS3231 keeps UTC, and the firmware applies CET/CEST.
- **Setup WiFi, always on:**
  - a password-protected access point; the password goes on a label on the back cover
  - off only during the nightly DCF77 window (about 2–4 a.m.) and during brief daytime retries
  - **The user's mother must never need to interact.** The config page is for the user and their sisters, rarely used.
  - It offers: set time from this phone, phrasing, brightness, optionally home WiFi/NTP, and maybe an option for ’S ISCH on or off.
- **DCF77:**
  - try at night first, then retry by day
  - auto-detect the signal polarity
  - fall back to the DS3231
  - It can't be received in the US. Test it with an emulator (a second ESP32 driving a wire loop) or in Germany.
- **Birthday:** the greeting lights rose (the date is a setting).
- **Setup button (IO1):** a backup only, reachable with the cover off.
- **Updates:** OTA.

## Other open items

- **Packing for the flight:** face-down in foam.

**Deferred minors from the 2026-12-12 review**, none affecting the prints:
- An embossed "TOP" mark on the cover would help.
- Some cover tests are loose: the USB ledge position, and `feature_footprints` being a parallel model.
- No test ties `COVER_POSTS` to `all_posts()`.
- `PlateLayout.keyholes` is now always empty.

## Stale docs

- The original spec still calls the LED strip **SK6812 RGBW**. It is **WS2812B RGB** (the README is fixed). For WLED: type WS281x, GRB.
- The original spec predates the closed back, the PETG change, the spacers and the runners. The 2026-12-12 spec and this file are current.
- The firmware spec (2026-12-15) and plan list the old pins (LED IO5, DCF77 IO3, button IO10) and plugs J1–J6. `config.h` and this file are current.

## How the user works

- **Equipment and software:** a hands-on maker with a Prusa XL (2 toolheads) and a LaserMATIC Mk2 XW diode laser. Uses PrusaSlicer 2.9.7, LightBurn and Fusion 360.
- **Testing:** likes to test with small printed samples, and shares photos and caliper measurements.
- **Communication:** brief. Wants practical answers, generated files ready to print, and **drawings or 3D pages** to understand designs.
- **Commits:** commit only when asked. The user said "commit it" for the 2026-12-14 work.
