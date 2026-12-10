# Swabian word clock: case, face and back plate generator

A Python generator for a 13 x 12 letter word clock. It writes the print files for the face
(black and clear or white PETG, printed face-down), the laser file for the 3 mm plywood back plate,
LED maps for the firmware, and PNG previews.

Geometry: 350 x 350 mm face, 25 mm cell pitch, case depth 45.2 mm (2.2 face + 25 chamber +
3 back plate + 15 electronics bay). Behind the face, a 0.4 mm clear (or white) backing fills
every letter cell, cut by the chamber walls. A thinner face let light through tiny gaps
between the printed lines; 2.2 mm with the backing (test sample 9) closed them. LEDs: SK6812 RGBW, 60 LEDs/m. The clock has 234 LEDs
(230 in the rows + 4 corner dots); the test piece has 12.

## 1. Generate

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m clock build
```

Files appear in `out/` (use `--out DIR` to change it). Options, all in mm:

| Flag | Default | Meaning |
|---|---|---|
| `--depth` | 25 | chamber depth |
| `--face-t` | 2.2 | face thickness |
| `--diffuser` | 0.4 | clear/white backing behind the letter cells |
| `--strip-w` | 12 | LED strip width (measure your strip) |
| `--notch-h` | 1.0 | height of the wall notches for the strips |

Output files:

- `face_black.stl`, `face_white.stl`: the clock.
- `test_black.stl`, `test_white.stl`: test piece, 2 rows x 4 cells (rows 9 and 10,
  columns 3 to 6: "L Z V K" over "N E P G"), about 118 x 68 mm. It holds part of the lit
  word ZEHNE, a filler next to it, and the hidden letters L (right above ZEHNE) and G.
  Two strip pieces of 6 LEDs each.
- `face.3mf`, `test.3mf`: the same black and white parts combined into one PrusaSlicer
  object each, with the toolheads already assigned.
- `backplate.svg`, `test_backplate.svg`: laser files for 3 mm plywood.
- `backplate.3mf`, `test_backplate.3mf`: the same plates to print instead (3 mm, black
  PETG, on tool 2). Same holes; the strip outlines, LED ticks and arrows are 0.4 mm deep
  grooves in the LED side, which faces up on the bed. Print as is, don't flip it.
- `led_map.json`, `test_led_map.json`: LED positions, chain order, rows, word keys.
- `preview_front.png` (example time 7:17), `preview_birthday.png` (7:17 plus the message),
  `preview_internals.png`.

## 2. Print (PrusaSlicer)

The meshes are already in print orientation (face-down, Z = 0 is the front) and share
coordinates. Do not rotate or mirror them. The test piece is not re-centred; PrusaSlicer
places it.

1. Open `test.3mf` (test piece) or `face.3mf` (full clock). Each is one object with two
   parts: "white" (the letters, clear or white PETG) on tool 1 and "black" on tool 2. If
   your toolheads are loaded the other way round, rebuild with
   `--black-tool 1 --white-tool 2`, or change the part's extruder in PrusaSlicer's object
   list.
   - Alternative: select `*_black.stl` and `*_white.stl` together, click Add, answer
     **Yes** to "multi-part object", then assign the black and white parts to their tools.
2. Use a textured or satin sheet, 0.2 mm layers, no supports.
3. Turn the wipe tower **off** and **ooze prevention on**, for the test piece and the full
   face. A 350 mm part leaves no room for a tower on the XL's 360 mm bed.

Seen from the top in PrusaSlicer the letters look mirrored. That is correct: the face is
printed face-down, so they read normally from the bottom view and from the front of the
finished clock.

## 3. Back plate: laser (LightBurn) or print

To print it instead of cutting it, use `backplate.3mf` (or `test_backplate.3mf`) and skip
the laser steps below. The strip tape sticks well to PETG, so no sealing coat is needed.

The SVG is drawn from the LED side. The full plate is 343.5 mm square.

1. Import `backplate.svg` and check that it measures 343.5 mm square.
2. Red layer: Cut, for 3 mm plywood. Blue layer: Line, low power, score only.
3. Put the plywood in with the LED side **up**, then run the job.

What is on the plate:

- Wire holes in the side channels, just below each row's strip level.
- Four Ø6 holes for the corner-dot LEDs.
- Two keyholes in the top margin, 120 mm apart.
- Seven post holes (Ø3.4) for M3 x 8 screws: four in the margins and three inside the grid
  at (162.5, 225), (150, 275) and (312.5, 50) mm. They go into M3 heat-set inserts (Ø4.0
  holes, 6 mm deep) in the case posts. The test plate has no posts: tape or clamp it on.
- Scored (blue) strip outlines with ticks at each LED centre and an arrow for the data
  direction.

Two more holes are in the bottom side wall of the case (already in the STL), inside the
15 mm electronics bay: Ø6 for the BH1750 light sensor (x = 175) and a 13 x 7 mm opening for
the USB-C power socket (x = 235, centred 3.2 mm behind the back plate).

## 4. Mounting the LED strips

Rows alternate direction (serpentine): row 0 runs left to right, row 1 right to left, and so
on. The scored arrow on each row shows the data direction. The four corner dots are the
last four LEDs of the chain (D4, D3, D2, D1).

1. Optional: seal the plywood with one thin coat of clear spray so the strip's adhesive holds.
2. Cut each row's strip to the count in `led_map.json`, `rows[].count`, at the copper cut
   marks.
3. Peel and stick it inside the scored outline. Every LED centre must sit on its tick, and
   the arrows printed on the strip must point the same way as the scored arrow.
4. Press firmly and add a drop of CA glue at both ends.
5. Wire the rows. On 10 of the 12 rows (all except rows 6 and 9) the strip ends and solder
   pads sit about 4 mm inside the outermost grid chambers, not in the side channel; on
   rows 6 and 9 the strip runs into the channel. So every jumper passes under the outer
   grid wall through the 1.0 mm edge notch. Use wire of 0.9 mm outer diameter or thinner
   (28 to 30 AWG PTFE or Kynar) for the row-to-row data jumpers (DOUT of one row to DIN of
   the next), through the wire holes. Feed 5 V and GND to the rows in parallel from the
   electronics bay through the wire holes (thicker wire in the bay), so that no thin
   jumper carries the current of the whole clock.
6. Mount each corner-dot LED (a single LED cut from the strip) on the BACK of the plate,
   LED face down into the Ø6 hole, and wire it in the bay. The chain order after the last
   row is D4, D3, D2, D1.
7. Seal after wiring: put black putty, black hot glue or foam in the outer-wall notches
   around the wires and in all wire holes, and cover the always-on power LEDs of the ESP32
   and clock modules with black tape. The two message letters at the right edge (rows 10
   and 11, column 12) depend on this seal.
8. The walls sit on the plate; the notches clear the strip. Make sure the plate sits flat
   on the wall tops.

Darkness check: in a dark room, with the test plate's holes covered, nothing but the lit
word may glow.

Wall hanging: put two screws in the wall, 120 mm apart, sticking out about 20 mm (bay 15 +
plate 3 + head). The screw shank must be 4.2 mm or thinner and the head 7.5 mm or smaller.
The keyholes are in the top margin of the back plate: keep the electronics in the bay clear
of the screws there.

Power is USB-C: a USB-C power breakout board with 5.1 kOhm resistors on CC1 and CC2 (without
them a USB-C charger stays off), fed by any USB-C charger of 15 W or more (5 V, 3 A). Wire
its VBUS and GND to the 5 V rail (1000 uF capacitor across it) that feeds the strips and the
ESP32's 5V pin; CC1, CC2, D+ and D- stay unconnected. The plate and opening fit the 20 x 15 mm
breakout with the socket on its edge and two 2 mm holes: it lies flat on the back of the
plate, socket against the inside of the bottom wall, held by two M2 x 8 screws and nuts
through the plate's two M2 holes (x = 227.5 and 242.5 mm). The plug's grip reaches in
through the 13 x 7 mm opening. Cover the board's always-on power LED with black tape (or
remove the resistor next to it), so no light gets into the bay. The firmware caps the LEDs
at 2.5 A. When you
program the ESP32 over its own USB port, unplug the USB-C power first (or update over WiFi).

Time: the DS3231 keeps the time (stored as UTC; the firmware applies German summer and
winter time). Set it once from your phone on the clock's setup page, or let the DCF77
receiver correct it every night; WiFi is optional.

DCF77 receiver (DCF-1060N-03A, CME6005 chip, 60 x 10 mm antenna rod, 25 x 11.5 mm board):
it goes in the top margin on the back of the plate, between the two keyholes, as far as
possible from the ESP32 and the USB-C board at the bottom. The plate has six zip-tie slots
for it: two straps for the rod (x = 140 and 176 mm, on the bare ferrite at both ends, not
over the copper coil) and one for the board (x = 205.5 mm); rod at x 128 to 188, board at
x 193 to 218, both centred on y = 14 mm. The coil's wires are very thin: never pull on them.
Wiring: VDD to the ESP32's 3.3V pin (not 5 V), G to GND, T to a free ESP32 input, P to GND
(P low = receiver on). Twist the T and G wires together on the way down to the ESP32.
DCF77 cannot be received in the US; reception is checked in Germany. If it is poor there,
the clock simply keeps running on the DS3231.

Pack the case face-down in foam for the flight.

## 5. Test lighting with WLED

No firmware work is needed for the test piece.

1. Flash WLED from https://install.wled.me (Chrome or Edge).
2. In LED preferences set the type to SK6812 RGBW and the LED count to `led_count` from
   `test_led_map.json` (12). Wire ESP32 GPIO, then a level shifter, to the strip's DIN at
   index 0, and 5 V and GND to the strip.
3. Make segments from `test_led_map.json`, `keys`. A key's indices may not be one
   contiguous range (the message letters, `MSG`, are spread over several rows), so make one
   segment per contiguous run of indices.
4. Light one key at a time (`H10`, part of the word ZEHNE; `MSG`, the hidden L and G) and
   check the others stay dark. The LED nearest the piece's left edge stays off on purpose:
   the test piece's own edge wall would crowd it.

## 6. What to check on the test piece

- Letter edges are crisp.
- No visible LED hotspots.
- **Message letters and fillers next to the lit ZEHNE stay completely dark.**
- Brightness is even between ZEHNE and the single letters.
- No white specks on the black face.
- With the clock off, in daylight, the message letters look the same as the filler letters.

Note any adjustment and the flag that changes it:

| Problem | Try |
|---|---|
| Hotspots behind letters | `--depth` larger, or a thicker `--diffuser` |
| Light bleeds between chambers | measure the strip thickness and rebuild with `--notch-h` = thickness + 0.2; seal the notches; make sure the plate sits flat on the wall tops; consider a black-PCB strip |
| Letters too dim | `--depth` smaller (keep `--face-t` at 2.2 or more, thinner faces let light through between the printed lines) |
| Strips do not fit between the walls | `--strip-w`, `--notch-h` |

Fillers next to lit words may get a little notch light; judge that on the test piece.

## 7. Changing spellings

Edit the token rows in `clock/layout.py`, run `pytest -q` (the row length, reading order and
LED coverage tests catch breakage), then `python -m clock build`. Swapping letters is free;
changing a word's length needs a grid rearrangement.
