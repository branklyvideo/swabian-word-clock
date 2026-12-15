# Handoff: Swabian word clock

*Last updated 2026-12-10. Read this first in a new session.*

## The project

- **What:** a Swabian-dialect word clock, a gift for the user's mother in Germany.
- **Deadline:** the handover in Germany, on a fixed date; the user sets it up there in person. The user builds it in the US.
- **Design:** [`docs/2026-12-07-swabian-word-clock-design.md`](2026-12-07-swabian-word-clock-design.md), the spec. Parts of it are outdated; see "Changes since the spec" below.
- **Plan for the case and front:** [`docs/superpowers/plans/2026-12-07-case-and-front.md`](superpowers/plans/2026-12-07-case-and-front.md). It's done, and later work built on it.
- **Shareable demo page:** https://claude.ai/artifact/13gVDnoPTc4HYNaAeDuuxq (artifact slug `005fd26e-6e76-41c2-adac-7408797e5ab6`, private to the user). Local copy in `demo/index.html`. It shows the final grid, a time slider, "Play the day", the phrasing switch and the birthday greeting.

## How the code works

Python generator in `clock/`, venv in `.venv` (Windows, Python 3.12).

```
.venv/Scripts/python -m pytest -q        # 100 tests, all passing at handoff
.venv/Scripts/python -m clock build      # writes everything into out/ (git-ignored)
```

| Module | Role |
|---|---|
| `layout.py` | The 13 × 12 letter grid: the single source of truth. Spelling changes go here. |
| `phrases.py` | `words_for(h, m, style)`. The time logic and reference for the firmware (traditional "schwaebisch" and "mixed"). |
| `dims.py` | Every measurement (`Dims`). |
| `leds.py` | LED positions, the serpentine chain, `led_map.json`, and `TEST_REGION`. |
| `glyphs.py`, `face2d.py`, `case3d.py` | Letters, chamber walls and notches, the 3D bodies. |
| `backplate.py` | `plate_layout()`, the shared plate shapes, plus the laser SVG. |
| `backplate3d.py` | The printable plate. |
| `export3mf.py` | PrusaSlicer multi-part 3MF writer. |
| `preview.py` | PNG previews. |
| `__main__.py` | The build command. |

**Files the build writes to `out/`:**

| File | What it is |
|---|---|
| `face.3mf` | The full face and case, one print, face-down. **Letters on tool 1, black on tool 2.** 350 × 350 × 60.2 mm. |
| `test.3mf` | A small test piece: 2 rows × 4 cells ("L Z V K" over "N E P G"), 118 × 68 mm. |
| `cover.3mf` | The back cover (added 2026-12-12), 350 × 350 × 3 mm, held by 6 separate spacers (`spacers.3mf`). It has keyholes, a second USB-C opening with a ledge, 2 foot bosses and 4 perfboard posts. Printed outer face down on tool 2. |
| `spacers.3mf` | The 6 spacers between the LED plate and the cover (added 2026-12-14): Ø9 × 30 mm, with a pilot hole at each end, printed standing. |
| `foot.3mf` | The table foot: an L that leans the clock back 15°, printed on its side. |
| `backplate.3mf`, `test_backplate.3mf` | Printable back plates, 3 mm, LED side up, guides as 0.4 mm grooves, plus raised rails (0.6 mm) along both edges of each strip with a 1 mm gap beside every LED centre (added 2026-12-11). |
| `backplate.svg`, `test_backplate.svg` | The same plates for the laser (LightBurn: red = cut, blue = score). |
| `led_map.json`, `test_led_map.json` | Which LED index lights which word. The clock has 234 LEDs (230 in rows plus 4 corner dots). The test piece has 12 (keys `H10` = part of ZEHNE, `MSG` = hidden L and G). |
| `preview_*.png` | Previews: the clock at 7:17, the same with the birthday message, and the internal walls/LEDs. |
| `*_black.stl`, `*_white.stl` | STL alternatives to the 3MFs. |
| `out/samples/` | The 2-letter test plates from the investigation below. They're made by the scripts in `docs/experiments/`, not by the build. |

**Build options:** `--face-t`, `--diffuser` (the clear backing), `--strip-w`, `--notch-h`, `--depth`, `--black-tool`, `--white-tool`.

## Decisions (all confirmed by the user)

- **Grid:** the letter grid (option B), with 4 corner minute dots. Traditional Swabian phrasing, with mixed as a setting. Hidden **ALLES GUTE MAMA** spread across rows 9–11; it glows rose on her birthday.
- **Spellings: FINAL (2026-12-12).** The user kept the current grid as it is. They checked the hourly phrases on the demo page and against a Swabian list they had. The only difference with that list is 7:40: the clock says "zehn nach halber achde", the list "fenf vor dreivirdl achde". "Fenf vor dreivierdl" would need DREI VIERDL after VOR on the face, which clashes with the Mixed setting's "vierdl vor", so it was dropped. The list also spells Virdl and Halbr, where the clock has VIERDL and HALBER. Showing ’S ISCH at every time could become a firmware option.
- **Materials:** everything in **PETG**. The user never uses PLA. Letters are **clear PETG on toolhead 1**, black on toolhead 2 (the 3MF defaults match this). **Never white:** in the user's test (2026-12-12), 2.2 mm white PETG letters let essentially no light through.
- **Face:** **2.2 mm** black face plus a **0.4 mm clear backing** behind every letter cell, cut by the chamber walls. This is sample 9, the result of the tests below.
- **Case:** 350 × 350 mm outer, 25 mm cell pitch, chamber depth 25 mm, back plate 3 mm, **electronics bay 30 mm**, and a 3 mm printed back cover. That makes 60.2 mm of walls and 63.2 mm in all (changed 2026-12-12, so the clock can also stand on a table).
- **Back plate:** printed in black PETG (the laser SVG stays available). **15 M3 posts, no heat-set inserts:** M3 screws self-tap into Ø2.6 × 12 mm pilot holes. 8 of the posts sit on row lines between letters, including inside lit words. 9 posts take M3 × 10. At the other 6 there are **separate printed spacers** (changed 2026-12-14, so no long screws are needed). Each is screwed onto the back of the LED plate from its LED side before the plate goes on, and the cover is screwed onto them from outside, with **12 × countersunk M3 × 8** (DIN 965) in all. Both the plate and the cover have 90° countersinks there, so the heads are flush and the clock hangs flat. The posts under the spacers only support the plate. The keyholes are in the back cover now.
- **LED power wiring (decided 2026-12-13):** two power runners (0.5 mm²) sit in grooves along the side channels on the LED side of the plate, 5 V on the left and GND on the right. Each row is tapped with one thin wire per side through the wall notch, which keeps the voltage along every row even. Only the data runs between rows. Both runners go down through the bottom wire holes to J3. The two options are drawn at https://claude.ai/artifact/PTRoDBDJFNJEZxDM4DFZeR, where the left panel shows the earlier single-sided version.
- **Hanging or standing:** keyholes in the cover (120 mm apart; wall screws stick out about 7 mm). For a table, a screw-on foot (2 × M3 × 12 into the cover's bosses) leans the clock back 15°; it needs about 15 cm of depth.
- **Electronics:** the perfboard sits on 4 posts inside the cover. The posts assume a 70 × 50 mm board with holes 2.5 mm in from the edges: confirm before printing the cover. The DS3231 goes on foam tape on the cover, and the BH1750 is glued behind the hole in the top wall. The DCF77 stays on the LED plate (zip ties).
- **Power:** **USB-C**. It uses the **"lonely binary" board, 24.2 × 19.2 mm**, with 5.1 kΩ CC resistors (the user has this one; measured 2026-12-14). Its holes are 16 mm apart, with their centres 5.0 mm behind the socket front, and the board's underside to the socket top is 4.8 mm. It sits flat on the back plate, held by **2 × M3 × 8 + nuts at (167, 342) and (183, 342)**, with its socket against the bottom wall. The opening is 13 × 7 mm, **centred at x = 175**, 3.2 mm behind the plate. A **second identical board** sits on a ledge in the cover, its socket centred 55 mm above the bottom edge, for standing. **Each board feeds the 5 V bus through its own 1N5822 diode**, so both can be plugged in at once. The light sensor hole is in the **top** wall at x = 260. The firmware caps the LEDs at 2.5 A.
- **Time:**
  - The **DS3231** holds UTC, and the firmware applies CET/CEST.
  - The user sets it once from a phone, via a "set time from this phone" button on the clock's own setup page.
  - **DCF77** corrects it every night. The module is DCF-1060N-03A (CME6005, 60 × 10 mm rod), mounted in the top margin with 6 zip-tie slots: rod at x 128–188, board at x 193–218, centre y = 14. Pins: VDD 3.3 V, G, T to a GPIO, P to GND.
  - **WiFi is optional.**
- **Perfboard:** layout in `docs/perfboard/perfboard.png` (generated by `perfboard.py`).
  - It assumes an **ESP32-C3 SuperMini**.
  - Pins: LED data **IO5**, then 74AHCT125 gate 4, then 330 Ω, then DIN. I²C on **IO6 SDA / IO7 SCL**. DCF77 T on **IO3**. Button on **IO10**.
  - The DS3231, BH1750 and DCF77 run on **3.3 V** (I²C pull-ups, and the DCF77's 3.3 V maximum). The strips and the 74AHCT125 run on 5 V.

## The face light-leak investigation (settled)

**Symptom:** with light behind the face, dotted pinholes showed in the black, about 1 mm from every edge.

**Cause:** the user's PrusaSlicer profile ("0.20mm STRUCTURAL @XLIS 0.4" with filament "OVERTURE PETG 1.75") uses an extrusion multiplier of **0.9** and an infill/perimeter overlap of **15%**. That leaves gaps between the perimeters and the infill that line up through every layer.

**What didn't help, or wasn't the cause:**
- Elephant foot compensation. The slicer test showed it only affects the object's outer edge. My early claim that it was the cause was wrong, and the change was reverted.
- Making the letters bigger than their holes.

**What helped:**
- A thicker face: 2.2 mm with the clear backing (sample 9) looked good. Going to 2.4 or 2.6 mm gave no further gain.
- A black backing with clear windows 0.3 mm smaller than each letter (sample 6) also worked, but looked a bit tight.

**Possible extra margin, never tested:** extrusion multiplier 1.0 and infill/perimeter overlap 40%.

The analysis scripts and result images are in `docs/experiments/`. They were one-off scripts with hard-coded paths, kept for reference.

## Changes since the spec (the spec is partly stale)

These have already landed in the code, README and parts of the spec:
- **PETG** throughout.
- The **2.2 mm face** with the 0.4 mm backing.
- The **USB-C** power input.
- **DCF77.**
- The **printed back plate.**
- The **small test piece.**

The **LED type is still described as SK6812 RGBW** in the spec and README. That needs updating once the RGB strip details are known.

## Open items (in order)

1. **LED strip details.** The user ordered **RGB** LEDs, not RGBW. Still unknown:
   - **chip**: WS2812B, 5 V, one chip per LED. The strip is the BTF-LIGHTING WS2812B "ECO" (Amazon B088BPGMXB). Amazon blocks fetches; the ASIN was matched through a third-party listing
   - **LEDs per metre**: **confirmed 60/m** (listing: 16.4 ft, 300 LEDs = 5 m). This is load-bearing, because the 25 mm cell pitch is 1.5 × the 16.67 mm LED pitch
   - **voltage / addressing**: must be 5 V, one chip per LED. A 12 V WS2811 strip addresses LEDs in groups of 3, which would break the grid
   - **strip width**: a photo (2026-12-11) shows a bare IP30 strip with a black PCB, about 10 mm wide, with cut pads at every LED. The default `strip_w` is now **10.0** (wall notches 11 mm, rails 10.4 mm apart). **Confirmed with calipers: 10.07 mm**, which leaves about 0.16 mm of play per side, so no rebuild is needed
   - **pitch: confirmed 16.7 mm, so `led_pitch` stays at 1000/60.** The user's caliper reading of 16.5 mm over a single gap was a reading error. A ruler photo (2026-12-11), measured against 52 ticks at 5 mm spacing, gave 16.70 mm per LED, or 200.4 mm over 12 gaps (16.5 mm would have given 198 mm). The unevenness on the test piece is therefore the intended pattern: 3 LEDs for every 2 letters, with some LEDs off near the walls

   With RGB, the firmware mixes warm white from R, G and B. Update the README's WLED type and the spec's parts list.
2. **ESP32 board model: confirmed ESP32-C3 SuperMini** (2026-12-12, the user has it). The perfboard stays as drawn. A loose nRF52840 "SuperMini" (nice!nano clone) that the user also has is not for the clock, because it has no WiFi.
3. **USB-C board:** done (2026-12-14). It is the lonely binary board, measured; the LED plate holes and the cover ledge are adapted (M3, 16 mm apart, 5.0 mm behind the socket front). No pad is needed under the board, because 4.8 mm matches the face's opening.
4. **Test print with real LEDs: PASSED (2026-12-12).** With N and E lit, both glow evenly with no hot spot. The hidden L/G and the fillers stay black, checked in a dark room too. Clear PETG letters are confirmed; white lets no light through. The test plate now has the rails.
5. **Spellings:** done, final 2026-12-12 (see Decisions).
6. **The full print: `out/face.3mf` is ready** (rebuilt 2026-12-12: 30 mm bay, centred USB-C, sensor in the top wall, 15 posts). `backplate.3mf` is ready too (item 3 done). Print `cover.3mf` only after the perfboard's hole spacing is measured.
7. **Next plan: the firmware.** Brainstorm, then write a plan. It must cover:
   - ESP32-C3 driving the RGB strip from `led_map.json` (indices and brightness weights)
   - the phrase logic from `phrases.py`, plus corner dots
   - auto-dim from the BH1750
   - DS3231 in UTC, with CET/CEST applied
   - the phone-time button on a captive-portal setup page
   - **the setup WiFi always on** (decided 2026-12-12): a password-protected AP, with the password on a label on the back cover. It is off only during the nightly DCF77 window (about 2–4 a.m.) and during brief daytime retries. **The user's mother must never need to interact**; the config page is for the user and their sisters and is rarely used. It offers set time from phone, phrasing, brightness, and optional home WiFi, and could add an option to light ’S ISCH or not.
   - DCF77 decoding: try at night first and retry by day, auto-detect the signal polarity, and fall back to the DS3231
   - optional WiFi/NTP (joining the home WiFi)
   - the birthday rose message
   - a 2.5 A power cap
   - a setup button on IO10, now only a backup that is reachable with the cover off
   - OTA updates

   DCF77 can't be received in the US. It can be tested with a DCF77 emulator (a second ESP32 driving a wire loop), or after arrival in Germany.
8. **Closed back, two USB-C inputs and a table foot: built on 2026-12-12** (spec in `docs/superpowers/specs/2026-12-12-closed-back-and-stand-design.md`, plan in `docs/superpowers/plans/2026-12-12-closed-back-and-stand.md`). It is committed on master (de78ec8, 2026-12-14). Later changes in the same commit: separate printed spacers, power runner grooves, and the measured lonely binary USB-C board. Still open: the perfboard's hole spacing (needed for `cover.3mf`), and packing for the flight (face-down in foam).

## How the user works

- Hands-on maker with a Prusa XL (2 toolheads) and a LaserMATIC Mk2 XW diode laser. Uses PrusaSlicer 2.9.7, LightBurn and Fusion 360.
- Prefers to test with small printed samples and shares photos of the results.
- Communicates briefly. Wants practical answers and generated files ready to print.
