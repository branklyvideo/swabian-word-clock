# Perfboard Re-layout Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A new perfboard layout with straight wiring and screw terminals (J1 and J3 merged), drawn from one model that a rule checker validates, and every guide, sticker, PDF and page that shows the board updated to match.

**Architecture:** One Python module, `clock/perfboard.py`, holds the board: its parts (pins with their nets), its wires and the pins the firmware uses. `clock/perfboard_check.py` tests a layout against the wiring rules and the netlist. The PNG script, the perfboard guide, the board-map sticker and the cover guide stop keeping their own copies of the layout: they draw from JSON that the model writes between markers in each page. This follows the pattern of `docs/cover/cover_data.py`.

**Tech Stack:** Python 3.12 (`.venv`), pytest, matplotlib (PNG), plain JS/SVG in standalone HTML pages, Edge headless for PDFs, arduino-cli via `firmware/tools/fw.py`.

**Spec:** `docs/superpowers/specs/2026-12-26-perfboard-relayout-design.md`

## Global Constraints

- Board 24 × 18 holes (7 × 5 cm), mounting holes 66 × 44 mm apart, unchanged. In hole units the mounting holes are at columns −1.49 and 24.49, rows −0.16 and 17.16 (0-based); the board outline runs from column −2.28 to 25.28 and from row −1.34 to 18.34.
- Coordinates in the model are 0-based (column, row), seen from the component side. Guide texts are 1-based ("column 3, row 4"). Never mix them.
- SuperMini chip side up, USB to the top. Seen from above, the left column holds IO5, IO6, IO7, IO8, IO9, IO10, IO20, IO21 (top to bottom); the right column, 6 holes to the right, holds 5V, GND, 3V3, IO4, IO3, IO2, IO1, IO0.
- Signal pins never use IO5, IO2, IO8, IO9, IO20 or IO21.
- Terminals: J1 is 5V, GND on a 5.08 mm screw terminal, so its pins are 2 holes apart. J2 is DATA, GND; J4 is VDD, G, T, P; J5 and J6 are VCC, GND, SCL, SDA. J2, J4, J5 and J6 are 2.54 mm terminals with adjacent pins. J3 no longer exists.
- Edges: power and LED data at the right edge, sensors along the bottom, USB to the top.
- Wiring rules:
  - Every wire runs along rows and columns, and an insulated wire has at most one bend.
  - Bare wires of different nets never share a hole.
  - A bare wire touches no pin of another net.
  - Insulated-over-bare crossings are declared and shown in the guide.
  - No heavy wire on the board.
- Bare tinned 0.6 mm wire for power on the solder side; thin insulated wire for signals.
- Stickers print black only on 4 × 6 in labels: nothing may depend on colour.
- The repo is public: no personal details in any file or commit.
- Commits end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **A part placed mirrored or rotated** (the first board's bug): the SuperMini's columns, the DIP-14's pin numbering and notch, C1's polarity. Tests pin the SuperMini pin order and the DIP-14 numbering (Task 1); the drawing shows the notch, C1's "−" and the USB end (Task 3).
2. **Guide text and drawing disagree**, most likely by one hole (0-based against 1-based). `describe()` prints the board 1-based (Task 2). Task 4's `test_guide_holes_exist` requires every "column N, row M" in the steps to name a hole the model uses.
3. **A terminal body hits a mounting hole, another part or the board edge, or its wire entry faces inwards.** The checker covers overlap, outline and mounting-hole clearance (Task 1); a layout test covers entry direction and edge distance (Task 2).
4. **The firmware and the board disagree on a pin**, or the DCF77 injection pin lands on a pin in use. The tests compare `config.h`, the `app.cpp` injection message and the bench checklist line with the model (Task 2).
5. **A page shows a stale board** because its data block wasn't rewritten. A test compares every page's data block with the model (Tasks 4–6).

---

### Task 1: Board model and rule checker

**Files:**
- Create: `clock/perfboard.py` (model types and part factories only in this task)
- Create: `clock/perfboard_check.py`
- Test: `tests/test_perfboard_check.py`
- Modify: `.github/workflows/firmware.yml:27` (add `tests/test_perfboard_check.py tests/test_perfboard.py` to the pytest list)

**Interfaces:**
- Produces, in `clock/perfboard.py`:
  - `Hole = tuple[int, int]`
  - `@dataclass(frozen=True) class Pin: name: str; hole: Hole; net: str | None; side: str = "r"`. `net=None` means it must stay unconnected; `side` ("l", "r", "u", "d") is where the label goes.
  - `@dataclass(frozen=True) class Part: ref: str; kind: str; pins: tuple[Pin, ...]; body: tuple[float, float, float, float]; step: int; entry: str | None = None`. `kind` is one of `esp`, `dip14`, `resistor`, `elko`, `ceramic`, `button`, `terminal`. `body` is (c0, r0, c1, r1) on the component side. `entry` is the edge a terminal's wire entry faces.
  - `@dataclass(frozen=True) class Wire: pts: tuple[Hole, ...]; net: str; bare: bool; step: int; label: str = ""`
  - `esp32c3_supermini(left_col: int, top_row: int, nets: dict[str, str | None], step: int) -> Part`. Its pins are keyed by the names in Global Constraints, and pins not in `nets` get `None`.
  - `dip14(ref: str, pin1: Hole, notch: str, nets: dict[int, str | None], step: int) -> Part`. `notch` is "u", "d", "l" or "r". Pins are counted anticlockwise from pin 1, seen from the component side, and named `"1 1OE"` … `"14 VCC"`.
  - `terminal(ref: str, first: Hole, along: str, pitch: int, pins: list[tuple[str, str]], entry: str, step: int) -> Part`. `along` is "c" or "r" (the direction the pins run); `pins` is a list of (label, net).
- Produces, in `clock/perfboard_check.py`:
  - `check(parts: Sequence[Part], wires: Sequence[Wire], cols: int = 24, rows: int = 18) -> list[str]` returns one readable message per violation, `[]` when the layout is clean.
  - `crossings(parts, wires) -> list[Hole]`, sorted: the holes where an insulated wire's path meets a bare wire of another net, its own endpoints excluded.

- [ ] **Step 1: Write the failing tests** in `tests/test_perfboard_check.py`. Build tiny boards from `Pin`, `Part` and `Wire`, and assert on `check()`:
  - `test_clean_board_passes`: two 1-pin parts on net "A", one bare wire between them → `[]`.
  - `test_diagonal_wire`: a segment that is neither horizontal nor vertical gives a message containing "diagonal".
  - `test_insulated_two_bends`: an insulated wire with 4 points gives "bends".
  - `test_bare_nets_share_hole`: bare "A" and bare "B" crossing at a hole gives "short".
  - `test_bare_over_foreign_pin`: a bare "A" wire passing over a pin of net "B", or of `None`, gives "short".
  - `test_insulated_end_not_on_net`: an insulated end on an empty hole gives "dangling"; an end on a pin of another net gives "short".
  - `test_net_split`: two "A" pins with no wire gives "not connected" and names the net.
  - `test_outside_grid`, `test_pins_share_hole`, `test_bodies_overlap`, `test_body_hits_mounting_hole` (a body within 0.9 holes of (24.49, −0.16)) and `test_body_off_board`: each gives one message.
  - `test_crossings`: an insulated "S" wire along row 5 over a bare "A" wire down column 3 gives `crossings() == [(3, 5)]`, and `check()` stays `[]`.
  - `test_esp_pin_order`: `esp32c3_supermini(2, 3, {}, 3)` puts IO5 at (2, 3), IO21 at (2, 10), 5V at (8, 3) and IO0 at (8, 10), and its body reaches above row 3 (the USB end).
  - `test_dip14_numbering`: with `notch="u"` and pin 1 at (12, 4), pin 7 is at (12, 10), pin 8 at (15, 10) and pin 14 at (15, 4). With `notch="l"` and pin 1 at (10, 9), pin 7 is at (16, 9), pin 8 at (16, 6) and pin 14 at (10, 6).
- [ ] **Step 2: Run them to see them fail.** Run `.venv/Scripts/python -m pytest -q tests/test_perfboard_check.py`. Expected: they fail with an ImportError.
- [ ] **Step 3: Implement the types, factories, `check()` and `crossings()`.**
  - A bare wire connects every hole on its path; an insulated wire connects only its two ends.
  - Find connectivity with union-find over holes.
  - The net-split check runs per net over the pins whose `net` is not None.
  - For body overlap, compare bounding boxes, with touching edges allowed. ESP pin columns are 6 apart.
- [ ] **Step 4: Run them to see them pass.** Same command; expected: all pass.
- [ ] **Step 5: Commit.** `git add clock/perfboard.py clock/perfboard_check.py tests/test_perfboard_check.py .github/workflows/firmware.yml`, then `git commit -m "Perfboard: board model and wiring rule checker"`.

### Task 2: The new layout and the firmware pins

**Files:**
- Modify: `clock/perfboard.py`. Add `PARTS`, `WIRES`, `CROSSINGS`, `AVOID_GPIO`, `firmware_pins()` and `describe()`.
- Modify: `firmware/wordclock/src/app/config.h:4-10`, `firmware/wordclock/src/app/app.cpp:347,534` (the injection messages), `firmware/wordclock/src/hw/button.h:2`, `firmware/wordclock/src/hw/dcf_pin.h:2`, and `docs/firmware-bench-checklist.md` (every IO number).
- Test: `tests/test_perfboard.py`

**Interfaces:**
- Consumes: Task 1's types, factories, `check`, `crossings`.
- Produces:
  - `PARTS: tuple[Part, ...]`, with refs `U1` (SuperMini), `U2` (74AHCT125), `R1`, `C1`, `C2` (100 nF, optional), `SW1`, `J1`, `J2`, `J4`, `J5`, `J6`.
  - `WIRES: tuple[Wire, ...]`, using the nets `5V`, `GND`, `3V3`, `LED` (ESP to the gate's A), `LEDY` (the gate's Y to R1), `DATA` (R1 to J2), `SDA`, `SCL`, `DCF` and `BTN`.
  - `CROSSINGS: tuple[Hole, ...]`
  - `AVOID_GPIO = frozenset({2, 5, 8, 9, 20, 21})`
  - `firmware_pins() -> dict[str, int]`, with the keys `PIN_LED`, `PIN_SDA`, `PIN_SCL`, `PIN_DCF` and `PIN_BUTTON`.
  - `describe() -> str`: every part's pins and every wire, 1-based, one per line. It also runs as `python -m clock.perfboard describe`.
  - Wire `step` values follow the guide: 5 power, 6 level shifter, 7 LED data, 8 sensors and button.

- [ ] **Step 1: Write the failing tests** in `tests/test_perfboard.py`:
  - `test_layout_is_clean`: `check(PARTS, WIRES) == []`, and `crossings(PARTS, WIRES) == sorted(CROSSINGS)`.
  - `test_level_shifter_gates`: on U2, exactly one gate has A on `LED`, Y on `LEDY` and OE on `GND`. The other three gates have OE and A on `5V` or `GND`, and Y on `None`. Pin 14 is on `5V` and pin 7 on `GND`.
  - `test_c2_across_vcc_and_4oe`: C2's pins are on 5V and GND, each within 2 holes of U2's pins 14 and 13.
  - `test_terminals`:
    - J1 has pins 5V and GND, 2 holes apart, with `entry == "r"`.
    - J2 has DATA and GND, with `entry == "r"`.
    - J4, J5 and J6 have the pin sets from Global Constraints, with `entry == "d"`.
    - J2, J4, J5 and J6 have adjacent pins.
    - Every terminal's pins lie within 2 holes of the edge its entry faces.
  - `test_firmware_pins_match_config`: parse `constexpr int (PIN_\w+) = (\d+);` from `config.h`.
    - Each value equals `firmware_pins()`, and none is in `AVOID_GPIO`.
    - `PIN_DCF_INJECT` is neither a used pin nor in `AVOID_GPIO`.
  - `test_injection_texts`: `app.cpp` contains `f"jumper IO{inject} to IO{dcf}"`, and the checklist contains `f"from IO{inject} to IO{dcf}"`.
- [ ] **Step 2: Run them to see them fail.** Run `.venv/Scripts/python -m pytest -q tests/test_perfboard.py`. Expected: ImportError (`PARTS` is undefined).
- [ ] **Step 3: Design the layout in `PARTS`, `WIRES` and `CROSSINGS`.** Iterate with `check()` until it is clean and `CROSSINGS` is as short as you can make it. A starting point that is known to work for the top half:
  - 5V bare along row 0, and GND bare along row 17.
  - The SuperMini at `left_col=2, top_row=3`.
  - The solder side between its pin columns (columns 3–7) is free, so use it for runs that leave pins sideways and then go straight down:
    - left-column signals turn right into it;
    - the ESP's GND and 3V3 pins turn left into it;
    - a lower entry drops in a column further from its own side.
    - Then nothing crosses (worked out: IO7 → column 3, IO6 → column 4, GND → column 6, 3V3 → column 7).
  - A horizontal DIP-14 (`notch="l"`) right of the SuperMini lets the LED data enter between its two pin rows and hop one hole into 4A. 4Y drops one row and runs straight right to R1, and R1 runs straight on to J2 DATA.
  - Two I²C terminals fed from one side always need at least one crossing (their SDA and SCL pairs interleave). Keep it to one insulated-over-insulated crossing, or declare it in `CROSSINGS` if it goes over bare wire.
  - The SuperMini's pin map follows from the layout; update `config.h` to match.
  - Move `PIN_DCF_INJECT` off any pin in use, and update the two `app.cpp` messages, `button.h`, `dcf_pin.h` and the checklist's IO numbers.
- [ ] **Step 4: Run the tests and the firmware checks.**
  - `.venv/Scripts/python -m pytest -q tests/test_perfboard.py tests/test_perfboard_check.py`: expected all pass.
  - `.venv/Scripts/python -m pytest -q`: expected all pass, the C++ host tests included.
  - `.venv/Scripts/python firmware/tools/fw.py compile` and `… compile --hwtest`: expected both build.
- [ ] **Step 5: Commit.** `git add clock/perfboard.py tests/test_perfboard.py firmware docs/firmware-bench-checklist.md`, then `git commit -m "Perfboard: straight-wire layout with screw terminals; firmware pins follow it"`.

### Task 3: The PNG from the model, and the user checkpoint

**Files:**
- Modify: `docs/perfboard/perfboard.py` (rewrite: draw from `clock.perfboard`)
- Output: `docs/perfboard/perfboard.png`

**Interfaces:**
- Consumes: `PARTS`, `WIRES`, `CROSSINGS`, `firmware_pins()` from Task 2.

- [ ] **Step 1: Rewrite `perfboard.py`** so it adds the repo root to `sys.path` (as `cover_data.py` does) and draws:
  - every body, by `kind`: the SuperMini with its USB tab, the DIP-14 with its notch, C1 with its "−" side, and terminals with their screws and an arrow for the wire entry;
  - every pin with its label on `side`;
  - bare wires as thick pale polylines and insulated ones as thin solid polylines with rounded corners;
  - a small ring at each crossing.

  The legend lists the nets with their pins from `firmware_pins()`. The terminals heading says "Screw terminals (J1 5.08 mm, the rest 2.54 mm)", and the notes drop "J3 and J2 carry the LED current".
- [ ] **Step 2: Render it and look.** Run `.venv/Scripts/python docs/perfboard/perfboard.py` and open the PNG. Check it against Global Constraints: the SuperMini's order, the notch, C1's polarity, and the terminals on their edges with entries facing outwards.
- [ ] **Step 3: Commit.** `git add docs/perfboard/perfboard.py docs/perfboard/perfboard.png`, then `git commit -m "Perfboard drawing from the board model"`.
- [ ] **Step 4: CHECKPOINT. Show the PNG to the user** and wait for approval. A change request goes back to Task 2 Step 3.

### Task 4: The perfboard guide

**Files:**
- Modify: `clock/perfboard.py` (add `js_data()` and `write_pages()`, and the `write` command)
- Modify: `docs/perfboard/assembly.html` (data block, drawing code, steps 1–12, parts list, wiring diagrams)
- Test: `tests/test_perfboard.py` (add `test_pages_carry_current_board`)

**Interfaces:**
- Produces:
  - `js_data() -> dict`, with the keys:
    - `parts`: `[{ref, kind, body, step, entry, pins: [[c, r, name, net, side]]}]`
    - `wires`: `[{pts, net, bare, step, label}]`
    - `crossings`: `[[c, r]]`
    - `pins`: the `firmware_pins()` dict
  - `PAGES: tuple[Path, ...]`, repo paths of the pages that carry the board (this task: `docs/perfboard/assembly.html`).
  - `write_pages() -> None` puts `json.dumps(js_data(), separators=(",", ":"))` between `/*BOARD*/` and `/*END*/` in every page in `PAGES`. It asserts exactly one marker pair per page. It runs as `python -m clock.perfboard write`.

- [ ] **Step 1: Write the failing tests.**
  - `test_pages_carry_current_board` checks, for each page in `PAGES`, that the text between the markers parses to `js_data()`.
  - `test_guide_holes_exist`: every `column (\d+),? row (\d+)` in the guide's `<ol>` of steps names, 1-based, a hole that holds a pin or a wire point in the model.

  Run them; expected FAIL (no markers yet, and the old texts name the old holes).
- [ ] **Step 2: Implement `js_data()` and `write_pages()`.** Replace `BUS`, `JMP`, `ESP_L`/`ESP_R`, `IC_L`/`IC_R` and `CONN` in `assembly.html` with `const B=/*BOARD*/{}/*END*/;`. Run `python -m clock.perfboard write`; the test passes.
- [ ] **Step 3: Rewrite `draw()` to loop over `B.parts` and `B.wires`.**
  - Draw polylines, with the same mirrored X for the solder side.
  - Highlighting works as before: by `step`, and parts by their own `step`.
  - Mark the crossings.
  - Remove the curve code.
- [ ] **Step 4: Rewrite the step texts and the reference parts.**
  - Rewrite steps 1–12 from `python -m clock.perfboard describe` (1-based).
  - The parts list gets screw terminals in place of JST/pin headers.
  - The wiring diagrams in `TERM` and the HTML:
    - J1 shows 5 V ← both USB-C VBUS through their 1N5822 (spliced into one lead) plus the left runner, and GND ← both USB-C GND plus the right runner, at most two conductors per screw;
    - J2 shows DATA and GND only;
    - J3 is deleted.
  - Step 9 (the multimeter) lists the new beep pairs.
  - Then check every "column N, row M" in the page against `describe()`, line by line. `test_guide_holes_exist` must pass.
- [ ] **Step 5: Check it in the browser.**
  - Serve the repo with `python -m http.server 8731 --bind 127.0.0.1` and open the guide in Playwright.
  - Step through 1–12 in both views: no console errors, each step highlights its parts, and the solder side is mirrored with readable labels.
  - Then take a print preview with `emulate_media print`.
- [ ] **Step 6: Commit.** Run `.venv/Scripts/python -m pytest -q tests/test_perfboard.py`, then `git add clock/perfboard.py docs/perfboard/assembly.html tests/test_perfboard.py` and `git commit -m "Perfboard guide: new layout, screw terminals, drawn from the model"`.

### Task 5: The stickers

**Files:**
- Modify: `docs/sticker/perfboard-sticker.html` (data block and drawing), `docs/sticker/sticker.html` (terminal table, pins line)
- Modify: `clock/perfboard.py` (`PAGES` += the board-map sticker)

**Interfaces:**
- Consumes: `js_data()`, `write_pages()` from Task 4.

- [ ] **Step 1: Make the test cover the sticker.** Add the sticker to `PAGES`, so `test_pages_carry_current_board` fails until it has markers. Run it; expected FAIL.
- [ ] **Step 2: Move the sticker onto the model's data.**
  - Replace the sticker's data consts with the `/*BOARD*/` block and draw from it, as in Task 4. It stays black only: tell nets apart by line weight and dashes, not by colour.
  - Run `write`; the test passes.
- [ ] **Step 3: Update `sticker.html`.**
  - The terminal table: J1 "5V · GND: USB-C in and LED runners", and J2 "DATA · GND". Delete the J3 row.
  - The pins line, from `firmware_pins()`.
- [ ] **Step 4: Check both stickers at 4 × 6 in print size** in Playwright (`emulate_media print`): the labels are readable, nothing clips, and there is no colour.
- [ ] **Step 5: Commit.** `git commit -m "Stickers: new board map and terminal list"`.

### Task 6: The cover and LED plate guides, and the J3 mentions

**Files:**
- Modify: `docs/cover/cover_data.py`. `data()["board"]` gets `{"parts": [[ref, kind, c0, r0, c1, r1]], "terminals": {ref: [c, r]}}` from `clock.perfboard`, where `terminals` holds the centre of each terminal's pins.
- Modify: `docs/cover/assembly.html`:
  - step 4's drawing loops over `D.board.parts`;
  - the `j1`/`j2`/`j4`/`j5` anchors in steps 6–7 come from `D.board.terminals`, and `j3` goes;
  - the texts of steps 4, 6 and 7 change: power into J1 with the two leads spliced first, then the runners go into J1's screws beside them.
- Modify: `docs/ledplate/assembly.html:152,162,181` (J3 → J1, plugs → screw terminal)
- Modify: `README.md:170`, `clock/backplate3d.py:34`, `tests/test_backplate3d.py:123` (comments: J3 → J1)
- Test: `tests/test_perfboard.py` (`test_cover_page_board`)

- [ ] **Step 1: Write the failing test.** `test_cover_page_board`: the `DATA` blob in `docs/cover/assembly.html` has `board.terminals` equal to the centres of the model's terminal pins, and has no `J3`. Run it; expected FAIL.
- [ ] **Step 2: Implement.** Make the `cover_data.py` change and run `.venv/Scripts/python docs/cover/cover_data.py`. Edit the drawing and texts. The test passes.
- [ ] **Step 3: Edit the LED plate guide, the README and the two comments.** `grep -rn "J3" docs README.md clock tests --include=*.html --include=*.md --include=*.py`. Expected: only historical specs and plans, and the handoff.
- [ ] **Step 4: Check both guides in Playwright.** Step through them: no console errors, and the cables run from the new terminal spots.
- [ ] **Step 5: Run the whole suite.** `.venv/Scripts/python -m pytest -q`: expected all pass.
- [ ] **Step 6: Commit.** `git commit -m "Cover and LED plate guides: runners into J1, board from the model"`.

### Task 7: PDFs, pages, handoff

**Files:**
- Output: `docs/perfboard/assembly.pdf`, `docs/cover/assembly.pdf`, `docs/ledplate/assembly.pdf`, `docs/sticker/sticker.pdf`, `docs/sticker/perfboard-sticker.pdf`
- Modify: `docs/HANDOFF.md` ("Start here" and "Pins"; also add the firmware spec's pin list to "Stale docs")

- [ ] **Step 1: Make the PDFs.** Serve the repo on 127.0.0.1 and run Edge headless for each page, with the command from HANDOFF "How PDFs are made" (`--print-to-pdf`, `--no-pdf-header-footer`, `--virtual-time-budget=8000`, a scratch `--user-data-dir`). Check the page counts: about 5 for the perfboard guide and 1–2 for each sticker. Then open the first page of each PDF and look at it.
- [ ] **Step 2: Republish the three guide pages.** First read `guide` topic `pages`. Then, for each page:
  - get it with `get_artifact` and `list_files`;
  - republish with `publish_files`, using the `read` value as `shared_live` (`artifact_title` too when it is public).

  The pages are perfboard `DCYmWKjTssibzKWFHL7m5d` (public), cover `D9Hcu1zSprhnHMAf6E1YVs` and LED plate `SdgQYuT5VNZm2haWHfjknT`.
- [ ] **Step 3: Update the handoff.** Record the new pins, the screw terminals, the merged J1, the model and its `write`/`describe` commands, and the next task (the bench checklist from section 0).
- [ ] **Step 4: Commit and push.** `git add` the PDFs, the handoff and the PNG if it changed. Commit with `git commit -m "PDFs and handoff for the new perfboard layout"`, then `git push`. Expected: CI green (watch with `gh run watch`).
