# Swabian word clock

A 35 x 35 cm word clock that tells the time in Swabian dialect: at 7:15 it reads ’S ISCH VIERDL
ACHDE, at 7:45 DREI VIERDL ACHDE. Four corner dots add the minutes in between. Hidden among the filler
letters is a greeting that glows, in rose, on one day of the year. The clock keeps time by itself:
from the internet when it's on a home WiFi, from the DCF77 time signal otherwise, and from a
battery-backed clock module in between; it switches between summer and winter time on its own. It
dims with the room. Its own setup WiFi opens a small page for the settings, and it installs firmware
updates from this repo's releases, going back to the previous version by itself if a new one fails.

**Deutsch:** Eine Wortuhr (35 x 35 cm), die die Uhrzeit auf Schwäbisch anzeigt: Um 7:15 leuchtet
’S ISCH VIERDL ACHDE, um 7:45 DREI VIERDL ACHDE. Vier Punkte in den Ecken zeigen die Minuten
dazwischen. Zwischen den Füllbuchstaben steckt ein versteckter Gruß, der nur an einem Tag im Jahr
leuchtet, in Rosa. Die Uhr stellt sich selbst: über das Internet, wenn sie im WLAN ist, sonst über
das Zeitsignal DCF77, und dazwischen hält ein Uhrenmodul mit Batterie die Zeit. Sommer- und Winterzeit
stellt sie selbst um, und ihre Helligkeit passt sie dem Raum an. Über ihr eigenes Einrichtungs-WLAN
öffnet sich eine kleine Seite für die Einstellungen. Neue Firmware holt sie sich selbst aus den
Releases dieses Repos; läuft eine neue Version nicht, kehrt sie von allein zur alten zurück.

The repo has two parts: a Python generator for the case, face and back plate (sections 1 to 7), and
the firmware (section 8).

A Python generator for a 13 x 12 letter word clock. It writes the print files for the face
(black and clear or white PETG, printed face-down), the laser file for the 3 mm plywood back plate,
LED maps for the firmware, and PNG previews.

Geometry: 350 x 350 mm face, 25 mm cell pitch, case depth 60.2 mm (2.2 face + 25 chamber +
3 LED plate + 30 electronics bay), closed by a 3 mm printed back cover: 63.2 mm in all. It
hangs on a wall or stands on a table on a small screw-on foot. Behind the face, a 0.4 mm clear (or white) backing fills
every letter cell, cut by the chamber walls. A thinner face let light through tiny gaps
between the printed lines; 2.2 mm with the backing (test sample 9) closed them. LEDs: WS2812B RGB, 60 LEDs/m, black PCB. The clock has 234 LEDs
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
| `--strip-w` | 10 | LED strip width (measure your strip): sets the back plate rails and the wall notches |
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
  grooves in the LED side, which faces up on the bed. Print as is, don't flip it. Each strip
  also gets two raised rails (0.6 mm high, 1.2 mm wide, strip width + 0.4 mm apart) that hold
  it sideways, with a 1 mm gap beside every LED centre. The rails stop 0.8 mm short of every
  chamber wall, so the walls still sit flat, and 3 mm short of each strip end for the wires.
- `cover.3mf`: the back cover that closes the electronics bay (black PETG, tool 2, printed
  outer face down, as the file is). It is held by six separate spacers (`spacers.3mf`); inside
  are the ledge for the second USB-C board, two bosses for the foot and four posts for the
  perfboard. Keyholes for hanging; see section 4.
- `spacers.3mf`: the six spacers between LED plate and cover (Ø9 x 30 mm, a pilot hole at each
  end), standing upright on the bed. Black PETG, tool 2.
- `foot.3mf`: the table foot (black PETG, tool 2). It lies on its side in the file, so the
  corner of the L is strong; print it as is.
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
4. `backplate.3mf`, `cover.3mf` and `foot.3mf` are single black parts: print them in black
   PETG on tool 2, as they are oriented in the files.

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
- No keyholes: they are in the back cover now.
- Fifteen post holes (Ø3.4): four in the margins and eleven inside the grid. The posts
  take self-tapping M3 screws in Ø2.6 pilot holes, 12 mm deep, so no heat-set inserts.
  - Eight of the grid posts sit on row lines between letters, also inside lit words. Their
    shadow falls on black face.
  - Nine take M3 x 10 screws.
  - At the six spacer positions (the four margin posts and (62.5, 175), (287.5, 175)) the
    plate has 90° countersinks on its LED side. The spacers are screwed on there with
    countersunk M3 x 8 from the LED side, heads flush, and the posts below only support the
    plate.
  - The test plate has no posts: tape or clamp it on.
- Scored (blue) strip outlines with ticks at each LED centre and an arrow for the data
  direction.

Two more holes are in the case walls (already in the STL), beside the 30 mm electronics bay:
- Ø6 for the BH1750 light sensor in the **top** wall (x = 260), so a table can't cover it
- a 13 x 7 mm opening for the USB-C socket in the bottom wall, centred (x = 175, 3.2 mm
  behind the LED plate)

## 4. Mounting the LED strips

Step-by-step bench guide with a drawing of the plate: `docs/ledplate/assembly.html` (open it in a
browser) or `docs/ledplate/assembly.pdf` to print. `docs/ledplate/plate_data.py` refreshes its drawing
from the generator.

Rows alternate direction (serpentine): row 0 runs left to right, row 1 right to left, and so
on. The scored arrow on each row shows the data direction. The four corner dots are the
last four LEDs of the chain (D4, D3, D2, D1).

1. Optional: seal the plywood with one thin coat of clear spray so the strip's adhesive holds.
2. Cut each row's strip to the count in `led_map.json`, `rows[].count`, at the copper cut
   marks.
3. Peel and stick it inside the scored outline. Every LED centre must sit on its tick, and
   the arrows printed on the strip must point the same way as the scored arrow. On the
   printed plate, drop the strip between the rails and line each LED up with the gaps in
   both rails. Solder the wires to the strip ends first: PETG softens at about 80 °C.
4. Press firmly and add a drop of CA glue at both ends.
5. Wire the rows. On 10 of the 12 rows (all except rows 6 and 9) the strip ends and solder
   pads sit about 4 mm inside the outermost grid chambers, not in the side channel; on
   rows 6 and 9 the strip runs into the channel. So every jumper passes under the outer
   grid wall through the 1.0 mm edge notch. Use wire of 0.9 mm outer diameter or thinner
   (28 to 30 AWG PTFE or Kynar) for everything that passes a notch. Between the rows,
   only the data runs (DOUT of one row to DIN of the next).
   - **Power runners:** one 0.5 mm² wire in each side groove of the LED side, **5 V on the
     left and GND on the right**. Feeding each row's 5 V at one end and GND at the other
     keeps the voltage along the row even, and 5 V and GND never meet at a tap.
   - **Taps, on the bench first:** strip about 5 mm in the middle of the runner wire
     without cutting it, wrap a thin wire round it, solder and insulate. Then press the
     runner into its groove and fix it with a dab of hot glue every 10 cm. This keeps the
     soldering iron away from the PETG.
   - **Each row gets two thin wires:** one from the left runner through the left notch to
     its 5 V pad, one from the right runner through the right notch to its GND pad.
   - **Both runners** go down through the bottom wire hole on their side to J1 in the bay:
     5 V on the left, GND on the right.
   - **J2** brings the data and GND to the start of row 1.
   - **Corner dots** take 5 V and GND from the nearest row end; every strip end has both
     pads.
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

### Back cover, hanging and standing

Step-by-step bench guide with a drawing of the cover: `docs/cover/assembly.html` (open it in a browser)
or `docs/cover/assembly.pdf` to print. `docs/cover/cover_data.py` refreshes its drawing from the generator.

- **Screws (no heat-set inserts).** Self-tapping M3 go into Ø2.6 pilot holes:
  - 9 x M3 x 10 for the LED plate, into the case posts
  - 12 x M3 x 8 **countersunk** (DIN 965) for the six spacers:
    - **before the LED plate goes on:** one from its LED side into each spacer, which then
      stands on the back of the plate
    - **later:** one from outside the cover into each spacer
    - Both the plate and the cover have 90° countersinks there, so the heads sit flush and
      the clock hangs flat.
  - 2 x M3 x 12 for the foot
- **Second USB-C board** on the ledge inside the cover, socket in the cover's opening, held
  by 2 x M3 x 8 screws and nuts.
- **Diodes.** Solder a 1N5822 diode inline at each USB-C board: VBUS to the anode, cathode
  to the 5 V bus, in heat-shrink. Then both sockets can be plugged in at once safely.
- **Perfboard** (layout `docs/perfboard/perfboard.png`; step-by-step soldering guide `docs/perfboard/assembly.html`, open it in a browser, or print `docs/perfboard/assembly.pdf`) on the cover's four posts, with M2 self-tapping screws. The posts fit a
  70 x 50 mm board with its holes 66 x 44 mm apart (measured).
- **DS3231** on foam tape beside the perfboard.
- **BH1750** glued behind the top-wall hole, with its chip over the hole.
- **Cables** from the cover to the LED plate in screw terminals, with about 20 cm of slack, so the
  cover can lie beside the clock when it's open.
- **WiFi label.** Stick a label with the clock's WiFi password on the cover.

**Hanging:** two screws in the wall, 120 mm apart, sticking out about 7 mm (cover 3 + head).
The screw shank must be 4.2 mm or thinner and the head 7.5 mm or smaller. Leave the foot off.

**Standing:** screw the foot onto the cover's two bosses near the bottom (2 x M3 x 12). The
clock leans back 15° on its back bottom edge and the foot, and needs about 15 cm of table or
shelf depth. Plug the USB-C cable into the back socket.

Power is USB-C: a USB-C power breakout board with 5.1 kOhm resistors on CC1 and CC2 (without
them a USB-C charger stays off), fed by any USB-C charger of 15 W or more (5 V, 3 A). Wire
its VBUS and GND to the 5 V rail (1000 uF capacitor across it) that feeds the strips and the
ESP32's 5V pin, each board through its own diode (see "Back cover" above); CC1, CC2, D+ and
D- stay unconnected.

The plate and opening fit the "lonely binary" USB-C board (24.2 x 19.2 mm, socket on its
edge, two mounting holes 16 mm apart, their centres 5.0 mm behind the socket's front). It lies
flat on the back of the plate with its socket against the inside of the bottom wall, held by
two M3 x 8 screws and nuts through the plate's two M3 holes (x = 167 and 183 mm). The face's
opening expects 4.8 mm from the underside of the board to the top of the socket, as measured. The plug's grip reaches in
through the 13 x 7 mm opening. Cover the board's always-on power LED with black tape (or
remove the resistor next to it), so no light gets into the bay. The firmware caps the LEDs
at 2.5 A. When you
program the ESP32 over its own USB port, unplug the USB-C power first (or update over WiFi).

Time: the DS3231 keeps the time (stored as UTC; the firmware applies German summer and
winter time). Set it once from your phone on the clock's setup page, or let the DCF77
receiver correct it every night; WiFi is optional.

DCF77 receiver (DCF-1060N-03A, CME6005 chip, 60 x 10 mm antenna rod, 25 x 11.5 mm board):
it goes in the top margin on the back of the plate, as far as possible from the ESP32 and
the USB-C boards in the lower half. The plate has six zip-tie slots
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
2. In LED preferences set the type to WS281x, colour order GRB, and the LED count to `led_count` from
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

## 8. Firmware

`firmware/wordclock/` is an Arduino sketch for the ESP32-C3 SuperMini (Arduino ESP32 core 3.3.8),
built with arduino-cli through `firmware/tools/fw.py`. All decisions (words, German time, DCF77
decoding, brightness, the current cap, the schedules) live in `src/core/` without Arduino code, and
`pytest` compiles and runs their C++ tests on the PC with the Zig compiler from `requirements.txt`.
The word and LED tables in `src/core/generated/` come from `python -m clock firmware`; a test fails
when they are stale. `src/hw/` drives the hardware and the network; `src/app/app.cpp` wires it up.

Setup: `pip install -r requirements.txt` into `.venv`; put arduino-cli into `.tools/arduino-cli/`
(the Windows zip from downloads.arduino.cc) or on the PATH; install the core `esp32:esp32@3.3.8` and
the library `Adafruit NeoPixel` 1.15.5.

```
.venv/Scripts/python -m pytest -q                              # Python and firmware logic tests
.venv/Scripts/python -m clock firmware                         # after changing the grid or phrases
.venv/Scripts/python firmware/tools/fw.py compile              # out/fw/firmware.bin
.venv/Scripts/python firmware/tools/fw.py upload --port COM5   # first flash, over USB
.venv/Scripts/python firmware/tools/fw.py upload --ip 192.168.4.1   # later, over WiFi
.venv/Scripts/python firmware/tools/fw.py monitor --port COM5
```

Build options: `--hwtest` (hardware test: LED walk, rows, white, words and dots, plus a serial report of the
perfboard), `--dev-cap` (LEDs capped at 0.4 A, for USB power from a PC), `--soak` (LED glitch test),
`--crash-test` (rollback test), `--dcf-inject` (DCF77 test signal on IO3 (jumper IO3 to IO0)), `--test-piece` (the 12-LED
test piece; local only, never released).

What it does:
- Shows the time like `clock/phrases.py`, traditional or mixed, with the corner dots; words fade over
  about a second. On the birthday set on the page, the greeting glows rose all day.
- Dims with the room between the "darkest" and "brightest" settings; never goes dark, never above 2.5 A.
- Keeps time: internet time every 6 hours on a home WiFi; DCF77 (night window 02:00 to 04:00, day
  retries at 11:00 and 16:00) only after 24 hours without any sync; the DS3231 (in UTC) in between.
  With no valid time at all, only the four corner dots glow.
- The setup WiFi `Wordclock` is always on, except while listening for DCF77 (and never while a phone is
  connected). Its password is made up on the first start, printed on the serial monitor at every boot
  and shown on the page: **put it on a label on the back cover**. Joining it opens the page; on the
  home WiFi the page is at `http://wordclock.local`.
- The setup button (cover off): hold 3 s to restart, 10 s for a factory reset (keeps the password).

Releasing a fix: set the new version in `firmware/wordclock/src/app/version_info.h`, commit, then
`fw.py release`. It tags `v<version>`; GitHub Actions tests, builds and publishes the release. The clock
checks once a day (between 13:00 and 17:00) and installs it. A new version must run for 10 minutes;
if it crashes or hangs before that, the clock goes back to the old one and never installs that
version again. `fw.py release --local` publishes from the PC instead.

Hardware checks for the bench and the handover: `docs/firmware-bench-checklist.md`.

Service stickers for the inside of the cover (4 × 6 in shipping label, cut in half): `docs/sticker/sticker.pdf`.
A map of the control board, component side and solder side, for the same label: `docs/sticker/perfboard-sticker.pdf`.
