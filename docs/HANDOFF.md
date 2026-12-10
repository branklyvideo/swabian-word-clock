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
.venv/Scripts/python -m pytest -q        # 81 tests, all passing at handoff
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
| `face.3mf` | The full face and case, one print, face-down. **Letters on tool 1, black on tool 2.** 350 × 350 × 45.2 mm. |
| `test.3mf` | A small test piece: 2 rows × 4 cells ("L Z V K" over "N E P G"), 118 × 68 mm. |
| `backplate.3mf`, `test_backplate.3mf` | Printable back plates, 3 mm, LED side up, guides as 0.4 mm grooves. |
| `backplate.svg`, `test_backplate.svg` | The same plates for the laser (LightBurn: red = cut, blue = score). |
| `led_map.json`, `test_led_map.json` | Which LED index lights which word. The clock has 234 LEDs (230 in rows plus 4 corner dots). The test piece has 12 (keys `H10` = part of ZEHNE, `MSG` = hidden L and G). |
| `preview_*.png` | Previews: the clock at 7:17, the same with the birthday message, and the internal walls/LEDs. |
| `*_black.stl`, `*_white.stl` | STL alternatives to the 3MFs. |
| `out/samples/` | The 2-letter test plates from the investigation below. They're made by the scripts in `docs/experiments/`, not by the build. |

**Build options:** `--face-t`, `--diffuser` (the clear backing), `--strip-w`, `--notch-h`, `--depth`, `--black-tool`, `--white-tool`.

## Decisions (all confirmed by the user)

- **Grid:** the letter grid (option B), with 4 corner minute dots. Traditional Swabian phrasing, with mixed as a setting. Hidden **ALLES GUTE MAMA** spread across rows 9–11; it glows rose on her birthday.
- **Spellings:** OCUVIA's spellings for now. The user confirms the final spellings by about **Dec 20**.
- **Materials:** everything in **PETG**. The user never uses PLA. Letters are **clear PETG on toolhead 1**, black on toolhead 2 (the 3MF defaults match this).
- **Face:** **2.2 mm** black face plus a **0.4 mm clear backing** behind every letter cell, cut by the chamber walls. This is sample 9, the result of the tests below.
- **Case:** 350 × 350 mm outer, 25 mm cell pitch, chamber depth 25 mm, back plate 3 mm, electronics bay 15 mm. Total case depth 45.2 mm.
- **Back plate:** printed in black PETG (the laser SVG stays available). 7 M3 posts with heat-set inserts. 2 keyholes in the top margin, 120 mm apart.
- **Power:** **USB-C**. It uses a 20 × 15 mm breakout with 5.1 kΩ CC resistors (the user's first pick; a 24 × 19 mm "lonely binary" board was the alternative). It sits flat on the back plate, held by **2 × M2 holes at (227.5, 344.3) and (242.5, 344.3)**, with its socket against the bottom wall. The opening is 13 × 7 mm at x = 235, centred 3.2 mm behind the plate. The firmware caps the LEDs at 2.5 A.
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
   - **chip**: probably WS2812B
   - **LEDs per metre**: **60/m is load-bearing**, because the 25 mm cell pitch is 1.5 × the 16.67 mm LED pitch
   - **strip width**: probably 10 mm, so rebuild with `--strip-w 10`

   With RGB, the firmware mixes warm white from R, G and B. Update the README's WLED type and the spec's parts list.
2. **ESP32 board model:** confirm it's the ESP32-C3 SuperMini, otherwise redraw the perfboard.
3. **USB-C breakout:** confirm the hole spacing is 15 mm. It was measured from a product photo.
4. **Test print with real LEDs:** the user prints `test.3mf` and `test_backplate.3mf`, mounts the 2 × 6 LEDs, and lights them with WLED. Check that the letters glow evenly and that the hidden L/G stay dark next to a lit ZEHNE.
5. **Spellings:** due about **Dec 20**. Edit `clock/layout.py`, run the tests, rebuild.
6. **The full print:** around Christmas.
7. **Next plan: the firmware.** Brainstorm, then write a plan. It must cover:
   - ESP32-C3 driving the RGB strip from `led_map.json` (indices and brightness weights)
   - the phrase logic from `phrases.py`, plus corner dots
   - auto-dim from the BH1750
   - DS3231 in UTC, with CET/CEST applied
   - the phone-time button on a captive-portal setup page
   - DCF77 decoding: a nightly sync, auto-detect of the signal polarity, and a fallback to the DS3231
   - optional WiFi/NTP
   - the birthday rose message
   - a 2.5 A power cap
   - a setup button on IO10
   - OTA updates

   DCF77 can't be received in the US. It can be tested with a DCF77 emulator (a second ESP32 driving a wire loop), or after arrival in Germany.
8. **Also still to design:** a cover for the electronics bay, and packing for the flight (face-down in foam).

## How the user works

- Hands-on maker with a Prusa XL (2 toolheads) and a LaserMATIC Mk2 XW diode laser. Uses PrusaSlicer 2.9.7, LightBurn and Fusion 360.
- Prefers to test with small printed samples and shares photos of the results.
- Communicates briefly. Wants practical answers and generated files ready to print.
