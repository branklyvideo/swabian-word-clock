# Swabian Word Clock: Design

*2026-12-07*

## Intent

A word clock that tells the time in Swabian dialect, as a gift for the user's mother in Germany. The inspiration is the OCUVIA "Lisa Schwäbisch" (€369–399, 40 × 40 cm, https://www.ocuvia.de/produkt/wortuhr-lisa-schwaebisch/). We build our own at a fraction of that price, using the user's own machines.

What makes it special:
- It speaks the way she speaks.
- A hidden **"ALLES GUTE MAMA"** in the filler letters glows only on her birthday.

Success: the user hands it over and sets it up in person, it shows the right time in natural Swabian, and she never has to touch it again.

## Goals

- Reads the time in **natural Swabian**, traditional phrasing by default ("vierdl achde" = 7:15, "dreivierdl achde" = 7:45).
- Looks like a **finished product** worthy of a gift. It should not look like a prototype.
- **Zero maintenance for her:**
  - always the correct time, including the summer/winter time change
  - survives power cuts
  - keeps running if her WiFi drops
  - needs no app
- **Comfortable at night:** dims automatically in a dark room.
- Shows the time to the minute: words in 5-minute steps plus 4 corner dots for the minutes in between.
- **Birthday surprise:** a hidden message that looks like random filler letters on normal days and glows in rose all day on her birthday.

## Non-goals

Alarm, weather, seconds, smart-home integration, battery operation, a phone app.

## Anti-goals (would count as failure even if it works)

- Anything she has to fiddle with or set up repeatedly.
- **Light bleeding** between letters or words, or uneven, patchy glow. Either one makes it look cheap. This matters even more for the hidden message: a faint glow behind the message letters on normal days would give it away.
- The hidden message being **easy to spot** before her birthday.
- Harsh blue-white light in the living room.
- A wrong time around the summer/winter time change, around the hour boundary, or after a power cut.
- Any noise (no fan, no buzzer).

## Constraints

- **Deadline:** finished and tested before the handover in Germany.
  - The user builds it in the US.
  - The user carries it in their luggage and sets it up in person at her home.
  - The user connects the clock to her WiFi at handover. That she has WiFi is assumed, not confirmed; without it the clock runs on its DS3231 and the time is set by hand during setup.
- **Power:** USB-C (decided 2026-12-10, easy to find chargers in Germany): any USB-C charger of 15 W or more (5 V / 3 A).
- **Spellings:** the user confirms them by **~Dec 20**, before the full face print. Changing a letter is free. Changing a word's length means rearranging the grid.
- **Machines:**
  - Prusa XL with **two toolheads** (360 × 360 × 360 mm), loaded with black and clear (or white) PETG. The user prints PETG only.
  - LaserMATIC Mk2 XW **diode** laser, bed 610 × 390 mm. It cannot cut clear or white acrylic.
- **Budget:** parts around $60–80, bought in the US (Amazon delivery times; AliExpress is too slow). The reference product costs €369–399.
- **Parts on hand:** the user has a TXS0108E level shifter.
- **Travel:** the case must survive the flight in carry-on luggage with padding.

## Approaches considered

**Overall build:**

1. **Buy a cheap English word clock (Stiles 8″, $36) and swap only its face.** Rejected. Its fixed English word zones light the current hour at "quarter past" and "half past", while Swabian names the next hour ("halber achde" at 7:30). Half past cannot be shown correctly at all, and the Swabian words don't fit the English word positions.
2. **Keep the cheap clock's case and replace its electronics.** Viable, but it locks us into an 8″ face and someone else's letter layout.
3. **Build from scratch (chosen).** We get the full size, our own layout, and the user's machines do the fabrication.

**Front panel:**

- Painted clear acrylic with the paint laser-ablated where the letters are. This is the OCUVIA glossy look, but it needs spray-painting skill and acrylic cut to size elsewhere.
- Laser-cut wood. Warm, but about 20 letters (A, B, D, O, R) have loose centers that need gluing back in.
- **3D-printed in two colors (chosen).** Black face with clear (or white) PETG letters filled in. Letters with closed centers are no problem, it's precise, and it uses the dual-head XL.

**Face layout:** both options were mocked up live in the browser (`.superpowers/brainstorm/…/content/layout.html`).

- A: OCUVIA-style word layout with a minute bar.
- **B: classic letter grid with corner minute dots (chosen).**

**Hiding the birthday message:** mocked up in `hidden.html`.

- **A: each message word on its own row, letters spread out among random fillers (chosen).**
- B: one letter per row, zig-zagging down the whole face. Hardest to spot, but reads like a puzzle.
- C: a smoked acrylic sheet over the face, so all unlit letters vanish. This would allow the full "ZUM GEBURTSTAG", but it changes the look of the whole clock.

"ZUM GEBURTSTAG" was dropped because GEBURTSTAG (10 letters) can't be spread out within a 13-letter row.

## Decided by the user

- Build from scratch.
- Face printed on the Prusa XL in black and clear (or white) PETG.
- **Letter grid** with 4 corner minute dots.
- **Traditional Swabian phrasing** as the default.
- Hidden **"ALLES GUTE MAMA"**, spread out within its rows (option A), lit on her birthday.
- The user confirms the spellings and sets up the clock in person in Germany.

## My calls (proposed; the user can override)

### Size

Outer size **350 × 350 mm**. That's a little smaller than the OCUVIA's 400 mm, so every big part prints or cuts in one piece. The grid is 13 × 12 cells of about 25 × 25 mm.

### Spellings

Use OCUVIA's Swabian spellings until the user confirms:

| Group | Words |
|---|---|
| Opening | 'S ISCH |
| Minutes | FENF, ZEHN, ZWANZICH, VIERDL, DREI (+VIERDL), HALBER, NACH, VOR |
| Hours | OISE, ZWOIE, DREIE, VIERE, FEMFE, SEGGSE, SIEBENE, ACHDE, NEUNE, ZEHNE, ELFE, ZWELFE |

There is no "UHR" on the hour: it reads "'s isch achde".

### Both phrasings on the face

The face carries the words for both phrasings, and a setting picks one:

| Time | Traditional (default) | Mixed |
|---|---|---|
| :00 | 's isch [H] | 's isch [H] |
| :05 | fenf nach [H] | fenf nach [H] |
| :10 | zehn nach [H] | zehn nach [H] |
| :15 | vierdl [H+1] | vierdl nach [H] |
| :20 | zehn vor halber [H+1] | zwanzich nach [H] |
| :25 | fenf vor halber [H+1] | fenf vor halber [H+1] |
| :30 | halber [H+1] | halber [H+1] |
| :35 | fenf nach halber [H+1] | fenf nach halber [H+1] |
| :40 | zehn nach halber [H+1] | zwanzich vor [H+1] |
| :45 | dreivierdl [H+1] | vierdl vor [H+1] |
| :50 | zehn vor [H+1] | zehn vor [H+1] |
| :55 | fenf vor [H+1] | fenf vor [H+1] |

- Minutes 1–4 past each 5-minute step light corner dots 1–4.
- **Rounding:** always round down (7:17 shows "vierdl achde" plus 2 dots).
- 0:00 and 12:00 read ZWELFE.
- "'S ISCH" is always lit.

### Letter grid (13 columns × 12 rows)

**Key:**
- `UPPER` = time word
- `lower` = filler letter (printed upper-case)
- `[X]` = hidden-message letter

Every row is exactly 13 cells.

```
R0   ’S ISCH k DREI m u a             'S ISCH, DREI
R1   VIERDL o FENF t p                 VIERDL, FENF
R2   ZEHN q ZWANZICH                   ZEHN, ZWANZICH
R3   NACH VOR HALBER                   NACH, VOR, HALBER
R4   OISE ZWOIE ELFE                   hours 1, 2, 11
R5   SIEBENE SEGGSE                    hours 7, 6
R6   ZWELFE k DREIE x                  hours 12, 3
R7   VIERE r b FEMFE u                 hours 4, 5
R8   ACHDE t j NEUNE o                 hours 8, 9
R9   ö [A] q [L] z v k [L] r [E] j [S] b            → ALLES
R10  ZEHNE p [G] y [U] x [T] ä [E]                  hour 10, → GUTE
R11  t ö [M] w k ü [A] b [M] r q j [A]              → MAMA
```

**Two deliberate changes from the earlier draft grid:**
"'S ISCH" is now contiguous (one 5-cell chamber), and the message letters
moved so each row's letters share column parity, so every message letter gets
a centered LED.

- Every time sentence reads top-left to bottom-right in order. Hour words never light together, so their order doesn't matter.
- The builder may change filler letters, but must avoid spelling real words by accident (e.g. "KARL" was avoided in R9).
- The message letters stay at their places, or keep the same irregular spacing.
- "'S" is one cell, with the apostrophe drawn small before the S.
- A live mockup of this grid is in `.superpowers/brainstorm/…/content/hidden.html` (option A).

### Birthday behavior

- On her birthday (a date set on the settings page; no birthday set means the feature is off), the 13 message letters glow **rose** all day.
- The time keeps showing in warm white alongside them.
- On every other day the message letters are completely dark, so the message chambers must be fully light-tight.

### Construction (front to back)

1. **Face and light chambers: one print, printed face-down.**
   - The first 2.2 mm is the face. Black PETG for the background; clear or white PETG fills each letter through the full face thickness, so the letters sit flush and need no glue. Behind it, a 0.4 mm clear backing fills every letter cell (cut by the chamber walls). Decided 2026-12-10 from printed samples: at 1.2 mm, backlight showed through tiny gaps between perimeters and infill; 2.2 mm + backing closed them.
   - Because the front is printed against the build sheet, the visible surface gets the sheet's finish. A textured or satin PEI sheet is suggested.
   - On top of the face, black PETG walls form the light chambers, about 25–30 mm deep:
     - one chamber per time word
     - **one chamber per hidden-message letter** (13)
     - four corner-dot chambers
   - Walls sit on the cell boundaries.
   - Filler letters sit behind solid black or sealed dead chambers, so they never glow.
   - The outer side walls of the case are part of the same print.
2. **Diffuser.** If the white letters alone don't give even light, add a thin white layer behind the letters, either printed in clear or white PETG (the same toolhead as the letters) or as tracing paper. This is to be tested in the first test print.
3. **Back plate.**
   - Laser-cut 3 mm plywood or MDF, 350 × 350 or just inside the shell.
   - LED strips are glued in rows on its front.
   - Keyhole slots for wall hanging.
   - Electronics on its back, inside a shallow printed cover.
4. **Light sensor.** Placed so it sees room light but not the clock's own LEDs. Suggestion: a sealed chamber behind an unused filler letter, or a small hole in the bottom side wall.

### Electronics

| Part | Notes |
|---|---|
| ESP32 board | e.g. ESP32-C3 SuperMini or ESP32 DevKitC |
| **SK6812 RGBW LED strip**, 5 V, 60 LEDs/m, warm-white variant | 12 rows × ~33 cm ≈ 4 m used, plus 4 single LEDs for the corner dots; buy a 5 m roll. Chosen over WS2812B for a warm, non-blue white; the RGB part gives the rose birthday color. |
| DS3231 clock module + CR2032 | Keeps time without WiFi or power; holds UTC, the firmware applies CET/CEST. Set once from a phone on the setup page (decided 2026-12-10). |
| **DCF77 receiver** DCF-1060N-03A (CME6005), 60 × 10 mm antenna | Bought 2026-12-10. Corrects the DS3231 nightly when reception allows. 3.3 V from the ESP32; pins VDD, G, T (signal), P (low = on). Mounted in the top margin of the back plate with zip ties, away from the electronics. Untestable in the US (only with a DCF77 simulator); WiFi becomes optional. |
| BH1750 light sensor | Shares the I²C bus with the DS3231 |
| Level shifter for the LED data line | The user owns a **TXS0108E**: try it first with a very short data line, OE tied to 3.3 V, no series resistor. If the LEDs flicker or show wrong colors, use a **74AHCT125** (buy one alongside the other parts as a backup; it costs about $2). |
| **USB-C power breakout with 5.1 kΩ CC resistors**, in a 13 × 7 mm opening in the bottom wall; any USB-C charger ≥ 15 W | 1000 µF capacitor across the strip power |
| One recessed push button on the back | WiFi reset / setup mode |

**LED placement.**
- At 60/m the LEDs are 16.7 mm apart, while cells are ~25 mm apart, so LEDs don't line up with letters. Within every 2 cells the pattern repeats: one cell gets 2 LEDs, the next gets 1.
- Every single cell therefore contains at least one LED, which matters for the single-letter message chambers.
- Offset the strip so no LED sits directly under a wall. Leave unused any LED that ends up shared between two chambers.
- In firmware, drive cells that have 2 LEDs at lower brightness, so single message letters glow as brightly as the rest.
- The four corner dots use single LEDs cut from the strip and wired in.

**Power.** At most ~6 words plus 13 message letters are lit at once; warm white typically draws well under 1 A. The firmware caps the LEDs at 2.5 A so a 5 V / 3 A USB-C charger is never overloaded.

### Firmware

| Area | Behavior |
|---|---|
| Time | NTP with time zone rules for Germany (CET/CEST) whenever WiFi is available. The DS3231 is the source of truth when offline. Sync the DS3231 from NTP. |
| First setup | Done by the user in person. With no known WiFi, the clock opens its own WiFi network with a setup page (captive portal). Connecting from a phone lets you pick her network, or skip WiFi and set the time by hand. Holding the back button re-opens setup. |
| Settings page | On the home network at `wortuhr.local`, plus a fallback IP shown during setup. It offers: brightness (min/max with auto-dim), phrasing (traditional/mixed), light color (default warm white), **her birthday (day + month)**, optional night-off hours. |
| Auto-dim | Driven by the BH1750, smoothed so the clock doesn't flicker in changing light. |
| Changes | Fade between old and new words, roughly 1 s. |
| Test mode | A hidden test mode on the settings page lights all chambers one by one and shows the birthday message. Used to check light bleed and LED mapping, and to show her the surprise if wanted. |

## Schedule (rough)

| When | What |
|---|---|
| Dec 7–10 | Order parts. |
| ~Dec 12–18 | Test print (2–3 grid rows, ~100 mm wide) with a short piece of LED strip. Settle letter thickness, diffusion, wall height, light bleed and whether message letters are fully dark when off. Firmware written and tested on the bench meanwhile. |
| ~Dec 20 | User confirms spellings; face design final. |
| ~Dec 21–28 | Full face print (15–25 h). One reprint fits if needed. |
| Late Dec–early Jan | Laser-cut back plate, wiring, assembly. Run the clock for several days to catch bugs (summer/winter time change logic can be tested by faking the date). |
| Handover | Pack it in carry-on and fly to Germany. |

## Left to the builder

- The exact grid pitch, font, letter size, wall thickness, and chamber depth.
- Final filler letters (following the grid rules above).
- How the diffuser is done.
- The LED strip offset and how LEDs map to chambers.
- Wiring layout.
- How the face and back plate attach (screws vs. clips).
- Firmware libraries and structure. The library must support RGBW, e.g. NeoPixelBus or Adafruit NeoPixel.
- Print settings.
- Whether the shell needs splitting if 350 mm doesn't fit the XL's dual-tool print area. Fallback: shrink to ~340 mm.
- Packaging for the flight.
