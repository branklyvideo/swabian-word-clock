# Swabian word clock: case, face and back plate generator

A Python generator for a 13 x 12 letter word clock. It writes the print files for the face
(black and white PLA, printed face-down), the laser file for the 3 mm plywood back plate,
LED maps for the firmware, and PNG previews.

Geometry: 350 x 350 mm face, 25 mm cell pitch, case depth 44.2 mm (1.2 face + 25 chamber +
3 back plate + 15 electronics bay). LEDs: SK6812 RGBW, 60 LEDs/m. The clock has 234 LEDs
(230 in the rows + 4 corner dots); the test piece has 31.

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
| `--face-t` | 1.2 | face thickness |
| `--diffuser` | 0 | diffuser layer thickness |
| `--strip-w` | 12 | LED strip width (measure your strip) |
| `--notch-h` | 1.0 | height of the wall notches for the strips |

Output files:

- `face_black.stl`, `face_white.stl`: the clock.
- `test_black.stl`, `test_white.stl`: test piece (rows 9 to 11, columns 0 to 6).
- `backplate.svg`, `test_backplate.svg`: laser files.
- `led_map.json`, `test_led_map.json`: LED positions, chain order, rows, word keys.
- `preview_front.png` (example time 7:17), `preview_birthday.png` (7:17 plus the message),
  `preview_internals.png`.

## 2. Print (PrusaSlicer)

The meshes are already in print orientation (face-down, Z = 0 is the front) and share
coordinates. Do not rotate or mirror them. The test piece is not re-centred; PrusaSlicer
places it.

1. Select `*_black.stl` and `*_white.stl` together and click Add (for the test piece, the
   two `test_*` files).
2. Answer **Yes** to "multi-part object".
3. Assign the black part to the black-PLA tool and the white part to the white-PLA tool.
4. Use a textured or satin sheet, 0.2 mm layers, no supports.
5. Turn the wipe tower **off** and **ooze prevention on**, for the test piece and the full
   face. A 350 mm part leaves no room for a tower on the XL's 360 mm bed.

Seen from the top in PrusaSlicer the letters look mirrored. That is correct: the face is
printed face-down, so they read normally from the bottom view and from the front of the
finished clock.

## 3. Laser (LightBurn)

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
15 mm electronics bay: Ø6 for the BH1750 light sensor (x = 175) and Ø11 for the 5.5 x 2.1 mm
panel DC socket (x = 235).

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

Electronics: the DC jack's nut must be 14 mm across corners or smaller (the hole centre is
7.5 mm from the plate back and from the rim). Pack the case face-down in foam for the
flight.

## 5. Test lighting with WLED

No firmware work is needed for the test piece.

1. Flash WLED from https://install.wled.me (Chrome or Edge).
2. In LED preferences set the type to SK6812 RGBW and the LED count to `led_count` from
   `test_led_map.json` (31). Wire ESP32 GPIO, then a level shifter, to the strip's DIN at
   index 0, and 5 V and GND to the strip.
3. Make segments from `test_led_map.json`, `keys`. A key's indices may not be one
   contiguous range (the message letters, `MSG`, are spread over several rows), so make one
   segment per contiguous run of indices.
4. Light one key at a time (for example `H10`, the word ZEHNE) and check the others stay dark.

## 6. What to check on the test piece

- Letter edges are crisp.
- No visible LED hotspots.
- **Message letters and fillers next to the lit ZEHNE stay completely dark.**
- Brightness is even between ZEHNE and the single letters.
- No white specks on the black face.
- With the clock off, in daylight, the message letters look the same as the filler letters
  (relevant once a diffuser is used).

Note any adjustment and the flag that changes it:

| Problem | Try |
|---|---|
| Hotspots behind letters | `--depth` larger, or `--diffuser` above 0 |
| Light bleeds between chambers | measure the strip thickness and rebuild with `--notch-h` = thickness + 0.2; seal the notches; make sure the plate sits flat on the wall tops; consider a black-PCB strip |
| Letters too dim | `--face-t` smaller, `--depth` smaller |
| Strips do not fit between the walls | `--strip-w`, `--notch-h` |

Fillers next to lit words may get a little notch light; judge that on the test piece.

## 7. Changing spellings

Edit the token rows in `clock/layout.py`, run `pytest -q` (the row length, reading order and
LED coverage tests catch breakage), then `python -m clock build`. Swapping letters is free;
changing a word's length needs a grid rearrangement.
