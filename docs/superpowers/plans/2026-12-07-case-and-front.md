# Case & Front Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A Python generator that turns the letter-grid layout into:
- print-ready STLs for the two-color face/case (black and white parts), plus a small test piece
- a laser-cut SVG for the back plate
- an LED map that the firmware will use

**Architecture:**
- One layout module (`clock/layout.py`) is the single source of truth for letters, words and chambers. Everything else derives from it, so a spelling change on Dec 20 is a one-line edit followed by a rebuild.
- 2D shapes (letters, walls, notches) are built with shapely in front-view coordinates.
- 3D bodies are made by extruding those shapes with manifold3d and exported with trimesh.
- The back plate is written as plain SVG in mm.
- The firmware is a separate, later plan. It consumes `out/led_map.json`.

**Tech Stack:** Python 3.12 (venv `.venv`), shapely, manifold3d, trimesh, numpy, matplotlib (glyph outlines via `TextPath`, PNG previews), pytest.

**Spec:** `docs/2026-12-07-swabian-word-clock-design.md`

## Global Constraints

- **Coordinates:** front-view, origin at the face's top-left corner, **x right, y down**, mm. Z = 0 is the front surface, and Z increases toward the back.
  - Print coordinates are X = x, Y = y, Z = z. The face prints face-down on the bed.
  - This is **not** mirrored: looking at the bed from below shows the front as the viewer sees it. Do not add a mirror transform.
- **Size:** outer 350 × 350 mm (must fit the Prusa XL's 360 × 360 bed). Side walls 3.0 mm thick.
- **Grid:** 13 columns × 12 rows. Cell pitch 25.0 × 25.0 mm. Grid origin at (12.5, 25.0), so the grid spans x 12.5–337.5 and y 25.0–325.0.
- **Depths:**

  | Part | Value |
  |---|---|
  | Face thickness | 1.2 |
  | Chamber depth | 25.0 |
  | Grid wall thickness | 1.2 |
  | Back plate | 3.0 |
  | Electronics bay | 15.0 |
  | Case depth (total) | 44.2 |

- **Letters:** font `C:/Windows/Fonts/bahnschrift.ttf`, cap height 14.0 mm, centered in the cell. White PLA through the full face thickness.
- **LEDs:** SK6812 RGBW, 60 LEDs/m, so pitch = 1000/60 mm. LED body 5.0 mm. Strip width 12.0 mm; this is a parameter, so measure the delivered strip.
  - LED clearance rule: a lit LED's center is at least 4.6 mm from its chamber's walls (2.5 body + 0.6 half-wall + 1.5 placement tolerance).
- **Notches:** cut into the back edge of every vertical grid wall where it crosses a strip. Width = strip width + 1.0, height 1.0.
- **Spellings and phrase table:** exactly as in the spec ("My calls → Spellings" and "Both phrasings on the face").
- **Laser SVG:** units mm. Cut = stroke `#FF0000`, score = stroke `#0000FF`, 0.1 mm wide, no fill (LightBurn layers).
- **Message letters must stay completely dark on normal days.** Every message chamber has dead (filler) cells to its left and right, never a lit chamber.

## Review Focus

1. **Mirrored front after the face-down print.** The front must read normally. Pinned by `test_front_reads_unmirrored` (Task 3) and `test_white_body_matches_2d_letters` (Task 4).
2. **Spelling edits on Dec 20** that break a row length or the reading order. Pinned by `test_rows_have_13_cells` and `test_every_sentence_reads_in_order` (Task 1).
3. **A lit chamber with no usable LED** after a layout edit, which would leave a word dark. Pinned by `test_every_lit_chamber_has_a_used_led` (Task 2).
4. **Light leaking into a message letter through the strip notches**, which would give the surprise away. Pinned by `test_message_letters_flanked_by_dead_cells` (Task 1).
5. **A non-watertight STL**, which PrusaSlicer "repairs" into the wrong shape. Pinned by `test_bodies_watertight` (Task 4).

## Changes to the spec's draft grid (deliberate)

- **R0:** "'S ISCH" is now contiguous ("’S" + "ISCH" in cells 0–4), so it forms one 5-cell chamber. A lone "’S" cell would need its own centered LED.
- **Message letters:** moved so each message row's letters share column parity. This lets every message letter get a centered LED (see Task 2):
  - R9: columns 1, 3, 7, 9, 11
  - R10: columns 6, 8, 10, 12 (unchanged)
  - R11: columns 2, 6, 8, 12

  The spacing stays irregular. Task 1 updates the spec's grid to match.

Final rows (fillers lower-case, `[X]` = message letter):

```
R0   ’S ISCH k DREI m u a
R1   VIERDL o FENF t p
R2   ZEHN q ZWANZICH
R3   NACH VOR HALBER
R4   OISE ZWOIE ELFE
R5   SIEBENE SEGGSE
R6   ZWELFE k DREIE x
R7   VIERE r b FEMFE u
R8   ACHDE t j NEUNE o
R9   ö [A] q [L] z v k [L] r [E] j [S] b
R10  ZEHNE p [G] y [U] x [T] ä [E]
R11  t ö [M] w k ü [A] b [M] r q j [A]
```

## File Structure

| File | Responsibility |
|---|---|
| `requirements.txt`, `.gitignore`, `pytest.ini` | Tooling |
| `clock/dims.py` | `Dims` dataclass with every measurement; cell/row geometry helpers |
| `clock/layout.py` | The grid text; cells, chambers, keys |
| `clock/phrases.py` | `words_for(h, m, style)`; the reference for the firmware |
| `clock/leds.py` | LED positions, used/unused, weights, chain order, `led_map.json` |
| `clock/glyphs.py` | Font → shapely polygons |
| `clock/face2d.py` | Letters, dots, walls, notches (2D, front-view) |
| `clock/case3d.py` | Black and white 3D bodies; full case and test piece |
| `clock/backplate.py` | Laser SVG |
| `clock/preview.py` | PNG previews |
| `clock/__main__.py` | `python -m clock build` |
| `README.md` | Build, print, laser, strip mounting, test-lighting steps |
| `tests/test_*.py` | One file per module |

---

### Task 1: Project setup, layout and phrases

**Files:**
- Create: `requirements.txt`, `.gitignore`, `pytest.ini`, `clock/__init__.py`, `clock/dims.py`, `clock/layout.py`, `clock/phrases.py`
- Create tests: `tests/test_layout.py`, `tests/test_phrases.py`
- Modify: `docs/2026-12-07-swabian-word-clock-design.md`. Replace the grid block with the final rows above and note the two deliberate changes.

**Interfaces:**
- Produces:
  - `Dims` (frozen dataclass; defaults from Global Constraints)
    - Fields: `outer, wall, face_t, pitch_x, pitch_y, grid_x0, grid_y0, chamber_depth, grid_wall, plate_t, bay, cap_height, led_pitch, led_body, led_clear, strip_w, notch_h, diffuser_t=0.0, dot_d=4.0, dot_box=10.0, dot_inset=12.5, post_d=9.0, insert_d=4.0, insert_depth=6.0, plate_hole_d=3.4, plate_clear=0.25, font`
    - Properties: `notch_w = strip_w + 1.0`, `case_depth = face_t + chamber_depth + plate_t + bay`
    - `DEFAULT = Dims()`
  - `Dims.cell_rect(row, col) -> tuple[float, float, float, float]` (x0, y0, x1, y1)
  - `Dims.row_center_y(row) -> float`
  - `POSTS = [(60.0, 12.5), (290.0, 12.5), (60.0, 337.5), (290.0, 337.5)]`
  - `dot_centers(d) -> dict[str, tuple[float, float]]`
    - Keys `D1`–`D4`, each `dot_inset` from both edges.
    - `D1` = (12.5, 12.5), `D2` = (337.5, 12.5), `D3` = (337.5, 337.5), `D4` = (12.5, 337.5).
  - `layout.ROWS = 12`, `layout.COLS = 13`
  - `layout.Cell(row, col, char, key: str | None)`
  - `layout.Chamber(id, key: str | None, row, col_start, col_end)` (end exclusive; `key=None` means dead)
  - `layout.cells() -> list[Cell]` (row-major)
  - `layout.chambers() -> list[Chamber]` (maximal same-key runs within a row)
  - `layout.chamber_of(row, col) -> Chamber`
  - Lit keys: `SISCH DREI VIERDL FENF ZEHN ZWANZICH NACH VOR HALBER H0…H11 MSG`. Corner dots are `D1` (top-left), `D2` (top-right), `D3` (bottom-right), `D4` (bottom-left); they are not grid cells.
  - `phrases.words_for(hour: int, minute: int, style: str = "schwaebisch") -> list[str]`
    - Style is `"schwaebisch"` or `"mixed"`.
    - Returns keys in sentence order, starting with `SISCH`, then `D1`…`Dn` for `minute % 5`.

- [ ] **Step 1: Set up the project.**
  - `git init`
  - `.gitignore`: `.venv/`, `out/`, `.superpowers/`, `__pycache__/`
  - `requirements.txt`: `shapely manifold3d trimesh numpy matplotlib pytest`
  - `python -m venv .venv && .venv/Scripts/pip install -r requirements.txt`
  - `pytest.ini` with `testpaths = tests`

- [ ] **Step 2: Write failing tests.**

```python
# tests/test_layout.py
from clock import layout as L

def test_rows_have_13_cells():
    for r in range(L.ROWS):
        assert sum(1 for c in L.cells() if c.row == r) == 13

def test_apostrophe_s_is_one_cell():
    assert L.cells()[0].char == "’S" and L.cells()[0].key == "SISCH"

def test_message_spells_alles_gute_mama_in_reading_order():
    assert "".join(c.char for c in L.cells() if c.key == "MSG") == "ALLESGUTEMAMA"

def test_message_letters_flanked_by_dead_cells():
    for ch in (c for c in L.chambers() if c.key == "MSG"):
        assert ch.col_end - ch.col_start == 1
        for col in (ch.col_start - 1, ch.col_end):
            if 0 <= col < L.COLS:
                assert L.chamber_of(ch.row, col).key is None

def test_each_hour_word_once():
    keys = [c.key for c in L.chambers()]
    for h in range(12):
        assert keys.count(f"H{h}") == 1
```

```python
# tests/test_phrases.py
import pytest
from clock.phrases import words_for
from clock import layout as L

@pytest.mark.parametrize("h,m,style,expected", [
    (7, 15, "schwaebisch", ["SISCH", "VIERDL", "H8"]),
    (7, 17, "schwaebisch", ["SISCH", "VIERDL", "H8", "D1", "D2"]),
    (7, 20, "schwaebisch", ["SISCH", "ZEHN", "VOR", "HALBER", "H8"]),
    (7, 45, "schwaebisch", ["SISCH", "DREI", "VIERDL", "H8"]),
    (0, 0, "schwaebisch", ["SISCH", "H0"]),
    (12, 30, "schwaebisch", ["SISCH", "HALBER", "H1"]),
    (23, 55, "schwaebisch", ["SISCH", "FENF", "VOR", "H0"]),
    (7, 15, "mixed", ["SISCH", "VIERDL", "NACH", "H7"]),
    (7, 40, "mixed", ["SISCH", "ZWANZICH", "VOR", "H8"]),
    (7, 45, "mixed", ["SISCH", "VIERDL", "VOR", "H8"]),
])
def test_words_for_examples(h, m, style, expected):
    assert words_for(h, m, style) == expected

@pytest.mark.parametrize("style", ["schwaebisch", "mixed"])
def test_every_sentence_reads_in_order(style):
    order = {ch.key: (ch.row, ch.col_start) for ch in L.chambers() if ch.key}
    for h in range(24):
        for m in range(60):
            pos = [order[k] for k in words_for(h, m, style) if not k.startswith("D")]
            assert pos == sorted(pos), (h, m, style)
```

- [ ] **Step 3: Run `.venv/Scripts/pytest -q` and confirm everything fails** (ImportError).

- [ ] **Step 4: Implement `clock/dims.py`, `clock/layout.py` and `clock/phrases.py`.**
  - Store the grid as a list of rows of `(text, key|None)` tokens, exactly the final rows above.
  - Split token text into cells with the regex `’?.`.
  - The phrase tables are copied verbatim from the spec. Hour key = `f"H{hour % 12}"`; the next hour is `(hour + 1) % 12`.

- [ ] **Step 5: Run `pytest -q` and confirm everything passes.** Then edit the spec's grid block as described in Files.

- [ ] **Step 6: Commit** with the message `feat: layout, phrases and dimensions`.

---

### Task 2: LED placement and map

**Files:**
- Create: `clock/leds.py`
- Test: `tests/test_leds.py`

**Interfaces:**
- Consumes: `Dims`, `layout.chambers()`, `layout.chamber_of()`, `phrases.words_for()`
- Produces:
  - `Led(index, row: int | None, x: float, y: float, key: str | None, chamber_id: int | None, used: bool, weight: int)`. `row` is `None` for corner dots.
  - `row_parity(row) -> str`: `"even"` or `"odd"`
  - `build_leds(d=DEFAULT, region=None) -> list[Led]`: chain order, `index == position`
  - `led_map(leds) -> dict` with:
    - `led_count`
    - `leds`: a list of dicts with the Led fields
    - `keys`: `{key: [indices of used LEDs]}`
    - `rows`: a list of `{row, direction "LR"|"RL", first_index, count, strip_start_x, strip_end_x}`
  - `Region(rows: range, cols: range)`, `TEST_REGION = Region(range(9, 12), range(0, 7))`

**Placement rule (pinned).** The cell pitch (25 mm) is exactly 1.5 × the LED pitch (16.667 mm), so the pattern repeats every two cells.

- **First LED center**, measured from the grid's left edge:

  | Row parity | First LED center | Result |
  |---|---|---|
  | `"even"` | 12.5 | LEDs exactly at the centers of even columns |
  | `"odd"` | 12.5 − 1000/120 ≈ 4.167 | LEDs exactly at the centers of odd columns |

- **LEDs in a row:** consecutive LEDs at `led_pitch` spacing, every one whose center lies strictly inside the grid (0 < x < 325, grid coordinates).
- **Choosing parity:**
  - A row containing single-cell lit chambers takes their column parity. Assert that they all share one parity.
  - Otherwise pick the parity with more used LEDs; on a tie, `"even"`.
- **`used`:** the LED center lies in a lit chamber and is ≥ `led_body/2 + grid_wall/2 + led_clear` (4.6 mm) from both edges of that chamber.
- **`weight`:**
  - For used LEDs: `round(255 * min_density / density)`, where `density = used LEDs in the chamber / cells in the chamber`, and `min_density` is the lowest density over all lit grid chambers.
  - Unused LEDs: 0. Dots: `used=True`, weight 255.
- **Chain order:** serpentine. Row 0 runs left→right, row 1 right→left, and so on. After the last row: D4, D3, D2, D1, at `dims.dot_centers(d)`.
- **Region:** `region` restricts the LEDs to cells in that region and restarts the serpentine at the region's first row (used for the test piece).

- [ ] **Step 1: Write failing tests.**

```python
# tests/test_leds.py
from clock.leds import build_leds, led_map, row_parity, TEST_REGION
from clock.dims import DEFAULT as D, Dims
from clock import layout as L
from clock.phrases import words_for

def _chamber_span(ch):
    x0 = D.grid_x0 + ch.col_start * D.pitch_x
    return x0, x0 + (ch.col_end - ch.col_start) * D.pitch_x

def test_every_lit_chamber_has_a_used_led():
    used = {l.chamber_id for l in build_leds() if l.used}
    assert all(ch.id in used for ch in L.chambers() if ch.key)

def test_message_letters_get_a_centered_led():
    leds = build_leds()
    for ch in (c for c in L.chambers() if c.key == "MSG"):
        x0, x1 = _chamber_span(ch)
        assert any(l.used and l.chamber_id == ch.id and abs(l.x - (x0 + x1) / 2) < 0.01 for l in leds)

def test_used_leds_clear_their_walls():
    for l in (l for l in build_leds() if l.used and l.row is not None):
        x0, x1 = _chamber_span(next(c for c in L.chambers() if c.id == l.chamber_id))
        assert min(l.x - x0, x1 - l.x) >= 4.6 - 1e-9

def test_chain_is_serpentine():
    rows = led_map(build_leds())["rows"]
    assert [r["direction"] for r in rows] == ["LR", "RL"] * 6
    assert all(rows[i]["first_index"] + rows[i]["count"] == rows[i + 1]["first_index"] for i in range(11))

def test_dots_last_in_order():
    assert [l.key for l in build_leds()[-4:]] == ["D4", "D3", "D2", "D1"]

def test_strip_ends_inside_case():
    for r in led_map(build_leds())["rows"]:
        assert r["strip_start_x"] >= D.wall + 0.5 and r["strip_end_x"] <= D.outer - D.wall - 0.5

def test_led_budget_fits_reel_with_test_piece():
    assert len(build_leds()) + len(build_leds(region=TEST_REGION)) <= 300

def test_weights():
    for l in build_leds():
        assert (150 <= l.weight <= 255) if l.used else l.weight == 0

def test_every_phrase_key_has_leds():
    keys = led_map(build_leds())["keys"]
    needed = {k for s in ("schwaebisch", "mixed") for h in range(24) for m in range(60) for k in words_for(h, m, s)}
    assert all(keys.get(k) for k in needed | {"MSG"})

def test_message_rows_parity():
    assert [row_parity(r) for r in (9, 10, 11)] == ["odd", "even", "even"]
```

- [ ] **Step 2: Run `pytest tests/test_leds.py -q` and confirm it fails** (ImportError).

- [ ] **Step 3: Implement `clock/leds.py`** following the placement rule above.
  - `strip_start_x` = first LED center − pitch/2; `strip_end_x` = last LED center + pitch/2. Both are in face coordinates.

- [ ] **Step 4: Run `pytest -q` and confirm everything passes.** Expect about 233 LEDs in the full map and 31 in the test map.

- [ ] **Step 5: Commit** with the message `feat: LED placement, weights and chain map`.

---

### Task 3: 2D face (glyphs, dots, walls, notches) and previews

**Files:**
- Create: `clock/glyphs.py`, `clock/face2d.py`, `clock/preview.py`
- Test: `tests/test_face2d.py`

**Interfaces:**
- Consumes: `Dims`, `layout.cells()`, `layout.chambers()`, `leds.build_leds()`
- Produces:
  - `glyph_polygons(text: str, cap_height: float, font_path: str) -> MultiPolygon`
    - Local coordinates, origin at baseline-left, **y down**.
    - Built with matplotlib `TextPath`, scaled so the "H" ink height equals `cap_height`.
    - Rings are combined even-odd, so counters (the holes in A, O, R) are holes.
  - `face2d.letters(d) -> MultiPolygon`: every cell's glyph, centered horizontally by ink bbox, baseline at `cell_y0 + pitch_y/2 + cap_height/2`
  - `face2d.dots(d) -> MultiPolygon` (circles of `dot_d` at `dims.dot_centers(d)`)
  - `face2d.WallSeg(x0, y0, x1, y1, vertical: bool, row: int | None)`
  - `face2d.wall_segments(d) -> list[WallSeg]`
  - `face2d.walls(d) -> MultiPolygon` (segments buffered to `grid_wall`, flat caps, plus the four dot boxes)
  - `face2d.notches(d) -> MultiPolygon`: one rectangle per vertical segment, `notch_w` tall in y and centered at `row_center_y`, `grid_wall + 0.4` wide in x and centered on the wall
  - `preview.render_front(path, lit_keys=frozenset(), msg=False, d=DEFAULT)`
  - `preview.render_internals(path, d=DEFAULT)`

**Wall rule (pinned):**
- A vertical segment goes on every in-row boundary between two different chambers where at least one is lit, plus the grid's left and right edges, for every row.
- A horizontal segment goes on every boundary between rows where at least one of the two cells is lit, plus the grid's top and bottom edges, for every column.
- Each segment is exactly one cell long.

- [ ] **Step 1: Write failing tests.**

```python
# tests/test_face2d.py
from shapely.geometry import box, LineString
from clock import face2d as F, layout as L
from clock.dims import DEFAULT as D, Dims

def _glyph(row, col):
    return F.letters(D).intersection(box(*D.cell_rect(row, col)))

def test_front_reads_unmirrored():
    g = _glyph(9, 3)                      # the "L" of ALLES
    x0, y0, x1, y1 = g.bounds
    w, h = x1 - x0, y1 - y0
    assert g.intersection(box(x0 + 0.6 * w, y1 - 0.2 * h, x1, y1)).area > 0      # foot bottom-right
    assert g.intersection(box(x0 + 0.6 * w, y0, x1, y0 + 0.5 * h)).area == 0     # nothing top-right
    assert g.intersection(box(x0, y0, x0 + 0.3 * w, y1)).area > 0.4 * g.area     # stem on the left

def test_glyphs_stay_off_the_walls():
    for c in L.cells():
        x0, y0, x1, y1 = D.cell_rect(c.row, c.col)
        assert box(x0 + 1.5, y0 + 1.5, x1 - 1.5, y1 - 1.5).contains(_glyph(c.row, c.col))

def test_walls_separate_every_lit_chamber():
    walls = F.walls(D)
    for c in L.cells():
        here = L.chamber_of(c.row, c.col)
        x0, y0, x1, y1 = D.cell_rect(c.row, c.col)
        if c.col < 12:
            right = L.chamber_of(c.row, c.col + 1)
            if right.id != here.id and (here.key or right.key):
                assert walls.contains(LineString([(x1, y0 + 1), (x1, y1 - 1)]))
        if c.row < 11 and (c.key or L.chamber_of(c.row + 1, c.col).key):
            assert walls.contains(LineString([(x0 + 1, y1), (x1 - 1, y1)]))

def test_walls_never_touch_letters():
    assert F.walls(D).intersection(F.letters(D)).area == 0

def test_one_notch_per_vertical_segment_sized_from_strip():
    d = Dims(strip_w=10.0)
    n = F.notches(d)
    assert len(n.geoms) == sum(1 for s in F.wall_segments(d) if s.vertical)
    assert all(abs((g.bounds[3] - g.bounds[1]) - 11.0) < 1e-6 for g in n.geoms)
```

- [ ] **Step 2: Run `pytest tests/test_face2d.py -q` and confirm it fails.**

- [ ] **Step 3: Implement `clock/glyphs.py` and `clock/face2d.py`.**

- [ ] **Step 4: Implement the previews in `clock/preview.py`** (matplotlib, 4 px/mm, PNG).
  - `render_front`: black face; unlit letters at 15% white; lit keys warm white `#fff4dc`; message letters rose `#ffd0dc` when `msg=True`.
  - `render_internals`: lit chambers light gray, dead chambers dark, walls black, used LEDs green dots, unused LEDs red, chain index next to every 5th LED, notches blue.

- [ ] **Step 5: Run `pytest -q` and confirm everything passes.** Open the two PNGs (from a scratch call) and check by eye that the letters read correctly and every lit word has green LEDs.

- [ ] **Step 6: Commit** with the message `feat: 2D face geometry and previews`.

---

### Task 4: 3D bodies (full case and test piece)

**Files:**
- Create: `clock/case3d.py`
- Test: `tests/test_case3d.py`

**Interfaces:**
- Consumes: everything from `face2d`, `Dims`, `POSTS`, `Region`, `TEST_REGION`
- Produces:
  - `black_body(d=DEFAULT, region=None) -> trimesh.Trimesh`
  - `white_body(d=DEFAULT, region=None) -> trimesh.Trimesh`

**Z stack (pinned).** `wall_top = face_t + chamber_depth`.

| Part | Z range | Footprint |
|---|---|---|
| Face, black | 0 – `face_t` | outline − letters − dots |
| Face, white | 0 – `face_t` | letters ∪ dots |
| Diffuser, white (only if `diffuser_t > 0`) | `face_t` – `face_t + diffuser_t` | each lit chamber's interior and dot box interior, minus walls |
| Grid walls, black | `face_t` – `wall_top` | walls; notches removed from `wall_top − notch_h` to `wall_top` |
| Side walls, black | full case: 0 – `case_depth`; test piece: 0 – `wall_top` | full case: 3 mm ring on the outline; test piece: 3 mm ring |
| Posts, black (full case only) | `face_t` – `wall_top` | `post_d` cylinders at `POSTS`, with an `insert_d` hole `insert_depth` deep from `wall_top` |
| Bottom side-wall holes (full case only) | centered at Z = `wall_top + plate_t + bay/2` | sensor Ø6 at x = 175 and DC socket Ø11 at x = 235, both teardrop-shaped with the point toward +Z so they print without support |

**Outline:**
- Full case: the 350 × 350 square.
- Test piece:
  - Outline = the region's grid rectangle grown by 9 mm. The outer 3 mm of that is the side-wall ring, so the inner cavity = the grid rectangle grown by 6 mm.
  - The region's grid rectangle gets an outer wall ring (grid wall thickness).
  - Letters and walls are clipped to that rectangle.

- [ ] **Step 1: Write failing tests.**

```python
# tests/test_case3d.py
from shapely.ops import unary_union
from clock.case3d import black_body, white_body
from clock.leds import TEST_REGION
from clock import face2d as F
from clock.dims import DEFAULT as D

def test_bodies_watertight():
    for b in (black_body(), white_body(), black_body(region=TEST_REGION), white_body(region=TEST_REGION)):
        assert b.is_watertight and b.is_volume

def test_fits_prusa_xl():
    ext = black_body().extents
    assert ext[0] <= 350.01 and ext[1] <= 350.01 and abs(ext[2] - D.case_depth) < 0.01

def test_white_only_in_face_layers():
    assert white_body().bounds[1][2] <= D.face_t + D.diffuser_t + 1e-6

def test_bodies_do_not_overlap():
    assert black_body().intersection(white_body()).volume < 1.0

def test_white_body_matches_2d_letters():
    sec = white_body().section(plane_origin=[0, 0, D.face_t / 2], plane_normal=[0, 0, 1])
    planar, T = sec.to_planar()
    area_2d = unary_union([F.letters(D), F.dots(D)]).area
    assert abs(planar.area - area_2d) / area_2d < 0.01

def test_letter_probe_lands_on_white_at_same_xy():
    from shapely.geometry import box
    pt = F.letters(D).intersection(box(*D.cell_rect(9, 3))).representative_point()   # inside the "L"
    assert white_body().contains([[pt.x, pt.y, D.face_t / 2]])[0]

def test_notch_cut_from_wall_back_edge():
    wall_top = D.face_t + D.chamber_depth
    x = D.grid_x0                       # grid's left outer wall
    y = D.row_center_y(10)
    b = black_body()
    assert not b.contains([[x, y, wall_top - D.notch_h / 2]])[0]
    assert b.contains([[x, y, D.face_t + 5]])[0]

def test_test_piece_is_small():
    ext = black_body(region=TEST_REGION).extents
    assert ext[0] < 200 and ext[1] < 100
```

  The `trimesh.Trimesh.intersection` call needs manifold3d as its engine. That is installed in Task 1.

- [ ] **Step 2: Run `pytest tests/test_case3d.py -q` and confirm it fails.**

- [ ] **Step 3: Implement `clock/case3d.py`.**
  - Convert shapely polygons (including holes) to `manifold3d.CrossSection`, `extrude()`, then `translate` in Z.
  - Combine with boolean ops, convert to `trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts)`.
  - Do not mirror (see Global Constraints).

- [ ] **Step 4: Run `pytest -q` and confirm everything passes.**

- [ ] **Step 5: Commit** with the message `feat: 3D black/white bodies for case and test piece`.

---

### Task 5: Back plate SVG

**Files:**
- Create: `clock/backplate.py`
- Test: `tests/test_backplate.py`

**Interfaces:**
- Consumes: `Dims`, `POSTS`, `dims.dot_centers`, `build_leds`, `led_map`, `Region`
- Produces: `backplate_svg(d=DEFAULT, region=None) -> str`

**Drawing (pinned).**

- **Orientation:** drawn as seen from the LED side, in face coordinates, so it is cut with the LED side facing up. `viewBox` = the plate rectangle in face coordinates. `width`/`height` attributes are in `mm`.
- **Plate rectangle:**
  - Full plate: the inner case cavity minus `plate_clear` per side, so (3.25, 3.25)–(346.75, 346.75).
  - Test plate: the test piece's inner cavity minus `plate_clear`.
- **Each element carries a `class`:** `cut` or `score`, and for score elements also `led-tick`, `strip`, or `arrow`.

| Element | Layer | Where |
|---|---|---|
| Outline | cut | the plate rectangle |
| Post holes (full plate only) | cut | Ø `plate_hole_d` at `POSTS` |
| Wire holes | cut | Ø5 at x = 7.75 and x = 342.25, at each row center (test plate: Ø4, 3 mm outside the region's left and right grid edges) |
| Dot holes (full plate only) | cut | Ø6 at each dot center |
| Keyholes (full plate only) | cut | centered at (115, 19.5) and (235, 19.5): a Ø8 circle plus a 4.5 mm wide slot running 9 mm toward −y, closed with a semicircle |

The keyholes sit in the top margin, so a screw head never lands on a strip or a chamber wall. The circle stays clear of the grid's top wall at y = 25 and of the posts. `width`/`height` are formatted with `f"{v:g}mm"`.
| Strip outlines | score | `strip` rectangle per row from `strip_start_x` to `strip_end_x`, height `strip_w`, centered on the row |
| LED ticks | score | `led-tick` per LED: a vertical line from `y_c − strip_w/2 − 3` to `y_c − strip_w/2 − 0.5` at the LED's x. These stay visible above the strip for alignment. |
| Direction arrows | score | `arrow` per row: a 4 mm triangle above the strip start, pointing in the data direction |

- [ ] **Step 1: Write failing tests.**

```python
# tests/test_backplate.py
import xml.etree.ElementTree as ET
from clock.backplate import backplate_svg
from clock.leds import build_leds, TEST_REGION
from clock.dims import POSTS

NS = {"s": "http://www.w3.org/2000/svg"}

def _root(**kw):
    return ET.fromstring(backplate_svg(**kw))

def test_size_in_mm():
    r = _root()
    assert r.get("width") == "343.5mm" and r.get("height") == "343.5mm"

def test_led_ticks_match_led_map():
    ticks = sorted(round(float(e.get("x1")), 2) for e in _root().iter() if "led-tick" in (e.get("class") or ""))
    assert ticks == sorted(round(l.x, 2) for l in build_leds() if l.row is not None)

def test_post_holes_match_posts():
    holes = {(round(float(c.get("cx")), 2), round(float(c.get("cy")), 2))
             for c in _root().iter("{http://www.w3.org/2000/svg}circle") if c.get("class") == "cut post"}
    assert holes == {(round(x, 2), round(y, 2)) for x, y in POSTS}

def test_layer_colors():
    for e in _root().iter():
        cls = e.get("class") or ""
        if cls.startswith("cut"):
            assert e.get("stroke") == "#FF0000"
        if cls.startswith("score"):
            assert e.get("stroke") == "#0000FF"

def test_test_plate_has_only_region_rows():
    assert sum(1 for e in _root(region=TEST_REGION).iter() if "strip" in (e.get("class") or "")) == 3
```

  Post holes use `class="cut post"`, which matches `test_post_holes_match_posts`.

- [ ] **Step 2: Run `pytest tests/test_backplate.py -q` and confirm it fails.**

- [ ] **Step 3: Implement `clock/backplate.py`** using string templating, with no SVG library.

- [ ] **Step 4: Run `pytest -q` and confirm everything passes.**

- [ ] **Step 5: Commit** with the message `feat: laser back plate SVG with strip placement marks`.

---

### Task 6: Build command and README

**Files:**
- Create: `clock/__main__.py`, `README.md`
- Test: `tests/test_build.py`

**Interfaces:**
- Consumes: all of the above
- Produces: `python -m clock build [--out out] [--depth 25] [--face-t 1.2] [--diffuser 0] [--strip-w 12] [--notch-h 1.0]`
  - Writes: `face_black.stl`, `face_white.stl`, `test_black.stl`, `test_white.stl`, `backplate.svg`, `test_backplate.svg`, `led_map.json`, `test_led_map.json`, `preview_front.png` (example time 7:17), `preview_birthday.png` (7:17 + message), `preview_internals.png`
  - Prints the LED totals (all, used) and the file list.

- [ ] **Step 1: Write a failing test.**

```python
# tests/test_build.py
import json, subprocess, sys

def test_build_writes_all_outputs(tmp_path):
    subprocess.run([sys.executable, "-m", "clock", "build", "--out", str(tmp_path)], check=True)
    names = {p.name for p in tmp_path.iterdir()}
    assert {"face_black.stl", "face_white.stl", "test_black.stl", "test_white.stl", "backplate.svg",
            "test_backplate.svg", "led_map.json", "test_led_map.json", "preview_front.png",
            "preview_birthday.png", "preview_internals.png"} <= names
    assert json.loads((tmp_path / "led_map.json").read_text())["led_count"] == len(
        json.loads((tmp_path / "led_map.json").read_text())["leds"])
```

- [ ] **Step 2: Run it and confirm it fails.**

- [ ] **Step 3: Implement `clock/__main__.py`** with argparse. Flags map onto `Dims` fields via `dataclasses.replace`.

- [ ] **Step 4: Write `README.md`** with these sections:
  1. **Generate:** venv setup; `python -m clock build`.
  2. **Print (PrusaSlicer):**
     - Select `*_black.stl` and `*_white.stl` together → Add.
     - Answer **Yes** to "multi-part object".
     - Black part → black-PLA tool, white part → white-PLA tool.
     - The parts are already face-down; don't rotate them.
     - Textured or satin sheet; 0.2 mm layers; no supports.
     - Wipe tower on.
  3. **Laser (LightBurn):**
     - Import `backplate.svg` and check it is 343.5 mm square.
     - Red layer = Cut for 3 mm plywood. Blue layer = Line, low power, score only.
     - Cut with the LED side **up**.
  4. **Mounting the LED strips:**
     - Optional: seal the plywood with one thin coat of clear spray, so the strip's adhesive holds.
     - Cut each row's strip to the count in `led_map.json → rows[].count`, at the copper cut marks.
     - Peel and stick it inside the scored outline, so that every LED center sits on its tick and the strip's own arrows point the same way as the scored arrow.
     - Press firmly, and add a drop of CA glue at both ends.
     - Solder jumpers at the row ends in the side channel (DOUT of one row → DIN of the next, plus 5 V and GND).
     - Glue single LEDs into the four dot holes' positions, with wires through the Ø6 holes.
     - The black chamber walls press down on the strips. The notches let them sit over the strip.
     - **Wall hanging:** two screws in the wall, 120 mm apart, sticking out about 20 mm (bay 15 + plate 3 + head). The keyholes are in the top margin of the back plate.
  5. **Test lighting with WLED (no firmware needed):**
     - Flash WLED from https://install.wled.me in Chrome.
     - LED type SK6812 RGBW, count from `test_led_map.json`.
     - Make one segment per key, using the index ranges in `test_led_map.json → keys`.
  6. **What to check on the test piece:**
     - Letter edges are crisp.
     - No visible LED hotspots.
     - **Message letters and fillers next to the lit ZEHNE stay completely dark.**
     - Even brightness between ZEHNE and the single letters.
     - Note any adjustments needed, with the flag that changes each: `--depth`, `--diffuser`, `--face-t`, `--notch-h`.

- [ ] **Step 5: Run the full suite with `pytest -q`; all tests must pass.** Then run `python -m clock build`; it must print the file list and about 233 LEDs.

- [ ] **Step 6: Commit** with the message `feat: build command and README`.

---

### Task 7: Checkpoint (the user prints the test piece) → final build

Not code. Steps:

- [ ] **Step 1:** Show the user `out/preview_front.png`, `out/preview_birthday.png` and `out/preview_internals.png`. Get an OK on the look.
- [ ] **Step 2:** The user measures the delivered strip's width and LED pitch. If they differ from 12.0 and 16.667, rebuild with `--strip-w`. If the LED pitch is not 16.667, stop and re-plan: the pitch ratio is load-bearing.
- [ ] **Step 3:** The user prints `test_black.stl` + `test_white.stl`, cuts `test_backplate.svg`, mounts 3 strip pieces, and lights them with WLED. They report back on the checklist in README §6.
- [ ] **Step 4:** Apply the findings as new `Dims` defaults; this is one commit per change, with tests still green. Rebuild the test piece if a change was large.
- [ ] **Step 5:** By Dec 20, the user confirms the spellings. Edit `clock/layout.py` and run `pytest -q`. The row-length and reading-order tests catch any spelling that changes length. Then rebuild and commit with the message `chore: final spellings`.
- [ ] **Step 6:** Final `python -m clock build` → hand over the full-print STLs and the back plate SVG.
