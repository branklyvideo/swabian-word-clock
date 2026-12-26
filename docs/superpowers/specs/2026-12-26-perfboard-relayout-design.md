# Perfboard re-layout: straight wiring, screw terminals (2026-12-26)

## Why

The first perfboard was built with the SuperMini's pin columns mirrored, so the user is building a new one. Its signal wires were long diagonals across the board. The new layout should be easy to solder by hand: wires that run along a row or a column, and as few heavy joints as possible. The clock is a gift with a fixed handover date, so the board has to work the first time.

## Approaches

- **A. Straighten only.** Same six terminals on the same edges; move the parts and pins so the wires run straight. Only the perfboard files change.
- **B. A, plus J1 and J3 merged into one 5.08 mm terminal (chosen).** Two wires per screw: the USB-C lead (spliced after the diodes) with the left runner on 5 V, the USB-C ground with the right runner on GND. The LED current then never crosses the board, so the heavy wires and their joints go away. The cover and LED plate guides need small edits.
- **C. B, plus one terminal for both I²C sensors.** Saves the SDA/SCL links between J5 and J6, but two thin wires in a small clamp hold less reliably, and the cover's cable routes change. Rejected for a clock that must run unattended.

## Decisions

- **Board unchanged:** 7 × 5 cm, 24 × 18 holes, mounting holes 66 × 44 mm apart.
- **Same edges as today:** the SuperMini's USB to the top; power and LED data at the right edge; the three sensor terminals along the bottom. The cover guide's cable routes stay valid.
- **Terminals (screw terminals):**
  - J1: 5V, GND. One 2-pin, 5.08 mm.
    - Takes the USB-C leads and the runners, two wires per screw.
    - C1 sits next to it.
  - J2: DATA, GND. One 2-pin, 2.54 mm. Its unused 5 V pin is gone.
  - J4, J5, J6: 4 pins each, 2.54 mm, either 4-pin blocks or two 2-pin blocks slid together.
  - J3 is retired; the other names stay, so the guides and stickers keep the names the user already knows.
- **Wire types:**
  - Bare tinned wire (0.6 mm) on the solder side for power.
  - Thin insulated wire for signals.
  - No heavy wire left on the board.
- **Wiring rules:**
  - Every wire runs along a row or a column; a signal wire has at most one bend.
  - Two bare wires never cross.
  - An insulated wire crosses a bare one only where it can't be avoided, and the guide says where.
- **Pins:**
  - Chosen so that each signal leaves its SuperMini pin in a straight line.
  - Never IO5 (it saw 5 V on the first board), nor the strapping pins IO2, IO8 and IO9.
  - Not IO20 or IO21 either (UART0; the boot log comes out of IO21).
- **The 100 nF capacitor:** a spot across the 74AHCT125's pins 14 (VCC) and 13 (4OE, tied to GND). It's optional; the board works without it.
- **No other part changes:** SuperMini, 74AHCT125 in a socket, R1 330 Ω, C1 1000 µF, SW1 (optional).

## Constraints the builder must keep

- `firmware/wordclock/src/app/config.h` holds the pins. The DCF77 injection test build drives IO4 (jumpered to IO3, bench checklist section on DCF77). If a signal takes IO4, move that injection pin to a free pin and update `app.cpp` and the checklist.
- Stickers print black only on a 4 × 6 in label: nothing may depend on colour.
- Labels stay readable on the solder-side view, which is mirrored.

## What changes

- `docs/perfboard/assembly.html`: board data (BUS, JMP, CONN, ESP, IC), step texts, parts list (screw terminals), the J1 and J2 wiring diagrams; J3 removed.
- `docs/perfboard/perfboard.py`: the PNG.
- `docs/sticker/perfboard-sticker.html` and `docs/sticker/sticker.html`: the board maps, the terminal list and the pins.
- `docs/cover/assembly.html`: the board drawing's terminals, and the steps for power into J1 and the cables to the plate (runners into J1).
- `docs/ledplate/assembly.html`: runners go to J1, not J3.
- `README.md`, `clock/backplate3d.py` and `tests/test_backplate3d.py`: the J3 mentions (the comments only).
- `firmware/wordclock/src/app/config.h`, and `app.cpp`, `button.h`, `dcf_pin.h` and the bench checklist where the pins change. Tests and the compile must still pass.
- The PDFs of every changed guide and sticker; republish the guides' claude.ai pages; update `docs/HANDOFF.md`.

**Checkpoint:** the new board drawing goes to the user before the other files are updated.

## Left to the builder

The exact part positions, the pin assignment, the pin order inside each terminal, and the step texts, all within the rules above.
