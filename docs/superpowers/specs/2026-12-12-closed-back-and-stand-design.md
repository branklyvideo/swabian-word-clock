# Closed back, two USB-C inputs and a table foot: design (2026-12-12)

## Why

The clock must be able to hang on a wall **or stand on a shelf or table**. Standing, its
back is visible and the electronics bay has to be closed. The bottom edge becomes the base,
so nothing the clock needs while standing can sit only in the bottom wall. All face changes
must land **before the full face print**, which is waiting on this.

## Goals, non-goals, anti-goals

- **Goals:**
  - a closed back
  - power from the bottom when hanging and from the back when standing, both sockets centred
  - a slightly thicker clock that stands on a table and is not knocked over by a light bump
  - it still hangs flat on a wall
  - simple to build
- **Non-goals:** no change to the letter grid, chambers, LED strips, rails, or the test piece.
- **Anti-goals:**
  - anything that would need the face reprinted later
  - harm when both USB-C sockets are plugged in at once

## Approaches considered

| | Approach | Trade-off |
|---|---|---|
| a | Thicker only | Simple, but a push of ~150 g at the top edge tips it onto its face |
| **b** | **Thicker + screw-on rear foot, clock leaning back 15°** | **One extra printed part and 2 screws; the foot comes off for the wall. Chosen by the user.** |
| c | USB-C only in the back, no foot | Needs a recessed cable channel to hang flat; still tips easily |

The user also chose **two USB-C sockets** (bottom for the wall, back for standing, both
centred) over a single socket.

## Design

```
 side view, standing                    side view, hanging
   face ▌▌▌ cover (back)                 wall ║▌▌▌ face
        ▌▌▌\  leans back 15°                  ║▌▌▌
        ▌▌▌ \ foot (screwed to cover)         ║▌▌▌
        ▀▀▀ ▀▀▀▀ (sole 70 mm)                 ║▀▀▀  ← bottom USB-C
          └ back USB-C above the foot
```

1. **Depth.** Bay 15 → **30 mm** (`Dims.bay`). The walls become 60.2 mm deep. The new back
   cover (3 mm, `Dims.cover_t`) sits on the rear edge of the walls, for **63.2 mm** in total.
2. **Face (`case3d`):**
   - The bottom-wall **USB-C opening moves from x 235 to x 175**, the centre. Its size
     (13 × 7 mm) and height (3.2 mm behind the LED plate) stay the same.
   - The **light sensor hole** (Ø6, BH1750) **moves from the bottom wall to the top wall**,
     at x 260, centred in the bay depth. Standing, the bottom wall faces the tabletop and the
     clock would dim itself.
3. **LED plate (`backplate`):**
   - The USB-C board's holes move to (167, 342) and (183, 342), as M3 clearance holes. These are
     the real "lonely binary" board's values (24.2 × 19.2 mm, holes 16 mm apart, 5.0 mm behind
     the socket front), measured 2026-12-14.
   - The **keyholes are removed**; they move to the cover.
   - Everything else is unchanged.
4. **Posts and screws (revised 2026-12-12): no heat-set inserts, no brass standoffs.**
   - **8 more posts in the face**, 15 in total:
     - they go on the row lines where cells meet, between letters
     - each keeps ≥ 2.6 mm clear of every letter shape and ≥ 1.6 mm clear of the strip rails
     - their shadow falls on black face
     - positions: (62.5, 75), (187.5, 75), (287.5, 75), (62.5, 175), (187.5, 175),
       (287.5, 175), (62.5, 275) and (287.5, 275)
     - Before: some spots on the LED plate were up to 158 mm from the nearest screw. After:
       no spot is more than 79 mm away.
   - **Every post gets an Ø2.6 × 12 mm pilot hole.** M3 screws cut their own thread in the
     PETG, as on the user's other mounts. These pilot holes replace the old Ø4 × 6 insert
     holes.
   - **LED plate:** M3 × 10 screws at the 9 posts that don't carry the cover.
   - **Cover (revised 2026-12-14): 6 separate printed spacers** (Ø9 × 30 mm, `spacers.3mf`)
     at the 4 margin posts and at (62.5, 175) and (287.5, 175). Each has a pilot hole at both
     ends, so only short screws are needed (the user's request).
     - Before the LED plate goes on, each spacer is screwed onto its back with a countersunk
       M3 × 8 from the LED side. The plate has 90° countersinks there, so the heads are flush
       and the case posts still rest on the plate.
     - The cover is screwed onto the spacers from outside with countersunk M3 × 8, also in
       90° countersinks, so the clock hangs flat.
     - The posts under the spacers only support the plate. It is held by its other 9 screws,
       and the cover hangs on the plate through the spacers.
5. **Cover** (new, `out/cover.3mf`, black PETG, printed outer face down, 350 × 350 × 3 mm):
   - 6 × Ø3.4 holes with countersinks for the spacer screws (see 4)
   - 2 keyholes at (115, 19.5) and (235, 19.5), the same shape as before. Hanging, the wall
     screws stick out only about 7 mm.
   - a USB-C opening (13 × 7 mm, rounded) at x 175, **55 mm above the bottom edge**
   - on the inside, a ledge for the second breakout: a 24 mm wide fin, 3 mm thick, reaching
     15 mm into the bay. The breakout lies on it with its socket against the opening and is
     held by 2 × M3 × 8 + nuts (Ø3.4 holes, 16 mm apart, 5.0 mm from the cover's inner face).
   - 2 bosses (Ø9, 6 mm tall) for the foot, at x 175 ± 12, 20 mm above the bottom edge.
     Each has an Ø2.6 × 8 mm pilot hole from the outer face, for a self-tapping M3.
6. **Foot** (new, `out/foot.3mf`, black PETG):
   - An L profile, 40 mm wide and 5 mm thick: a tongue 40 mm up the cover and a sole 70 mm
     along the table, with 75° between them, plus a full-width 9 mm fillet in the inner corner.
     It replaces the planned rib, which would have floated when printed. Nothing of the foot
     crosses the cover's line, so it seats flat.
   - 2 × M3 × 12 screws through the tongue, cutting into the cover's bosses.
   - Standing, the clock rests on its rear bottom edge and the sole, leaning back 15°. Its
     centre of mass is then about 13 mm behind the rear edge. A bump first has to rock it
     forward to upright before it can tip, and backward the foot holds it.
   - It needs about 15 cm of table or shelf depth.
   - Printed lying on its side (the L profile on the bed), so the corner is strong.
7. **Power:**
   - Two identical USB-C boards ("lonely binary", 24.2 × 19.2 mm, 5.1 kΩ CC resistors).
   - Each one's VBUS goes through its **own Schottky diode** (1N5822, 3 A) to the 5 V bus,
     soldered inline at the breakout and covered in heat-shrink. The GNDs are joined.
   - With both plugged in at once, nothing is harmed. The strip runs at about 4.5 V at
     full load, which is fine for WS2812B.
   - In the perfboard drawing, the J1 note changes to say that power arrives through
     the diodes.
8. **Electronics inside the bay** (approved 2026-12-12):
   - **Perfboard** (5 × 7 cm: ESP32-C3, 74AHCT125, setup button, connectors J1–J6) goes on
     **4 printed posts on the inside of the cover**, in the lower half and at least 200 mm
     from the DCF77 rod. The posts follow the board's mounting holes. A typical 5 × 7 cm
     board has Ø2 holes about 2 mm in from the edges; confirm by measuring. Fallback:
     double-sided foam tape.
   - The **DS3231 module** sits next to it on the cover, on double-sided foam tape.
   - The **BH1750** is glued or taped on the inside of the top wall, with its chip over the
     Ø6 hole.
   - **Unchanged:** the DCF77 (zip ties, top margin of the LED plate), the bottom USB-C
     board (LED plate) and the corner-dot LEDs (LED plate).
   - **Cables** from the cover to the LED plate plug into the perfboard's connectors and
     have about 20 cm of slack, so the cover can be laid beside the clock when it's open.
   - **No button hole in the cover.** The setup button stays on the perfboard as a backup
     for when the cover is off. Day-to-day setup goes over WiFi (see 9).
9. **Firmware requirements from this design** (for the firmware plan):
   - **No interaction for the user's mother:** it just runs.
   - The **setup WiFi is always on**, with a password printed on a label on the cover.
   - It switches off only during the nightly DCF77 sync window (about 2–4 a.m.), and for
     a few minutes during any daytime retry.
   - The DCF77 is tried at night first, then retried by day if that fails. The DS3231
     carries the time in between.
   - The config page is for the user and their sisters, rarely needed. It offers:
     - set the time from the phone
     - phrasing
     - brightness
     - optionally, joining the home WiFi
10. **Docs:** README (output files, print steps, hardware list, hanging and standing) and
    HANDOFF.

## Order of work

The face print is waiting, so build the **face changes first** (points 1 and 2: bay depth,
centred USB-C, sensor in the top wall). Then the LED plate, cover and foot.

## Left to the builder

- The rib shape and small radii on the foot.
- Tests for every point above. They follow the existing style, with point-in-mesh checks
  on the 3D bodies.
- The 3MF tool assignment for the cover and the foot (the black tool, like
  `backplate.3mf`).
