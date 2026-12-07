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
5. Turn the wipe tower on.

## 3. Laser (LightBurn)

The SVG is drawn from the LED side. The full plate is 343.5 mm square.

1. Import `backplate.svg` and check that it measures 343.5 mm square.
2. Red layer: Cut, for 3 mm plywood. Blue layer: Line, low power, score only.
3. Put the plywood in with the LED side **up**, then run the job.

What is on the plate:

- Wire holes in the side channels, just below each strip end.
- Four Ø6 holes for the corner-dot LEDs.
- Two keyholes in the top margin, 120 mm apart.
- Four post holes for M3 screws. They go into heat-set inserts (Ø4.0 holes, 6 mm deep) in
  the case posts.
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
5. Solder jumpers at the row ends in the side channel: DOUT of one row to DIN of the next,
   plus 5 V and GND. Wires go through the holes below the strip ends.
6. Glue a single LED at each of the four dot positions, wires through the Ø6 holes.
7. The black chamber walls press down onto the strips. The notches let the walls sit over
   the strip.

Wall hanging: put two screws in the wall, 120 mm apart, sticking out about 20 mm (bay 15 +
plate 3 + head). The keyholes are in the top margin of the back plate.

## 5. Test lighting with WLED

No firmware work is needed for the test piece.

1. Flash WLED from https://install.wled.me (Chrome or Edge).
2. In LED preferences set the type to SK6812 RGBW and the LED count to `led_count` from
   `test_led_map.json` (31).
3. Make segments from `test_led_map.json`, `keys`. A key's indices may not be one
   contiguous range (the message letters, `MSG`, are spread over several rows), so make one
   segment per contiguous run of indices.
4. Light one key at a time (for example `H10`, the word ZEHNE) and check the others stay dark.

## 6. What to check on the test piece

- Letter edges are crisp.
- No visible LED hotspots.
- **Message letters and fillers next to the lit ZEHNE stay completely dark.**
- Brightness is even between ZEHNE and the single letters.

Note any adjustment and the flag that changes it:

| Problem | Try |
|---|---|
| Hotspots behind letters | `--depth` larger, or `--diffuser` above 0 |
| Light bleeds into neighbours | thicker `--face-t`, check the wall fit |
| Letters too dim | `--face-t` smaller, `--depth` smaller |
| Strips do not fit between the walls | `--strip-w`, `--notch-h` |
