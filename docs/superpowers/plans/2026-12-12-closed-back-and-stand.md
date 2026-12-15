# Closed Back, Two USB-C Inputs and Table Foot Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the clock 18 mm deeper with a printed back cover (second USB-C socket, keyholes,
electronics posts), a screw-on table foot, a centred bottom USB-C opening and the light sensor
moved to the top wall.

**Architecture:** The face changes are constants and one `Dims` field in the existing
generator (`dims.py`, `case3d.py`). The LED plate loses its keyholes and centres its USB-C
holes (`backplate.py`). Two new modules build the new printed parts, each as one trimesh body
in print orientation: `cover3d.py` and `foot3d.py`. The build command writes them as
`cover.3mf` and `foot.3mf`.

**Tech Stack:**
- Python 3.12 (`.venv`)
- shapely, manifold3d and trimesh, via the existing `_solid` and `_to_trimesh` helpers in
  `case3d.py`
- pytest, with point-in-mesh tests (`mesh.contains`)

**Spec:** `docs/superpowers/specs/2026-12-12-closed-back-and-stand-design.md`

## Global Constraints

- **Material and units:** black PETG for the cover and the foot, which go on the black tool
  in their 3MF (`--black-tool`, default 2). All units are mm. Face coordinates are as before:
  x right, y down, as seen from the front.
- **Depth:**
  - `Dims.bay = 30.0`, so `case_depth` = 60.2
  - `Dims.cover_t = 3.0`
  - the clock's total depth is 63.2
- **Bottom-wall USB-C opening:** 13 × 7 mm at **x 175**, centred 3.2 mm behind the LED plate.
- **Light sensor hole:** Ø6, in the **top wall at x 260**, centred in the bay's depth. It is
  no longer in the bottom wall.
- **LED plate:**
  - **no keyholes**
  - USB-C M2 holes (Ø2.4) at **(167.5, 344.3)** and **(182.5, 344.3)**
- **Posts (revised):**
  - **no heat-set inserts.** Every post gets an Ø2.6 × 12 mm pilot hole for a
    self-tapping M3 (`Dims.pilot_d = 2.6`, `Dims.pilot_depth = 12.0`). These replace
    `insert_d` and `insert_depth`.
  - 8 more posts: `INNER_POSTS` gains (62.5, 75), (187.5, 75), (287.5, 75), (62.5, 175),
    (187.5, 175), (287.5, 175), (62.5, 275) and (287.5, 275), for 15 in total
- **Cover:**
  - 350 × 350 × 3 mm, sitting on the rear edge of the walls, printed outer face down
  - **6 printed tubes** (Ø9, height = bay = 30 mm) with Ø3.4 through-holes, at the 4 margin
    posts and at (62.5, 175) and (287.5, 175). M3 × 45 screws go through the cover, the
    tube and the LED plate into the post. No brass standoffs.
  - keyholes at (115, 19.5) and (235, 19.5), the same shape as before
- **Back USB-C:**
  - an opening of 13 × 7 mm (rounded ends) centred at **(175, 295)**, 55 mm above the bottom
    edge
  - an inside ledge spanning x 163–187, 3 mm thick, reaching 15 mm into the bay, with its top
    surface at y = 295 + 3.2
  - 2 × Ø2.4 holes through the ledge at x 167.5 and 182.5, 2.7 mm from the cover's inner face
- **Foot bosses:** Ø9, 6 mm tall, at **(163, 330)** and **(187, 330)**, each with an
  Ø2.6 × 8 mm pilot hole from the outer face, for self-tapping M3 × 12.
- **Perfboard posts:**
  - 4 posts (Ø6, 6 mm tall) with Ø1.8 holes for M2 self-tapping screws, for a
    70 × 50 mm board at x 200–270, y 240–290
  - holes 2.5 mm in from the edges: (202.5, 242.5), (267.5, 242.5), (202.5, 287.5) and
    (267.5, 287.5)
  - **The hole spacing must be confirmed against the user's board before the cover is
    printed.**
- **Foot:**
  - an L profile 40 mm wide (x 155–195), 5 mm thick
  - a tongue 40 mm along the cover and a sole 70 mm along the table, with **75°** between
    them, so the clock leans back 15°
  - one centre rib, 4 mm wide
  - 2 × Ø3.4 holes through the tongue, 20 mm along it from the corner, at x 163 and 187
- **No button hole in the cover.**

## Review Focus

1. **Cover features colliding inside the bay.** The ledge, foot bosses and perfboard posts
   must keep ≥ 3 mm clear of the 6 cover tubes and stay outside the DCF77 footprint
   (x 128–218, y 7–21). Test: `test_cover_features_keep_clear` (Task 3).
2. **The foot's holes not matching the cover's inserts**, which would leave the foot
   impossible to screw on. Test: `test_foot_holes_match_cover_inserts` (Task 4).
3. **The back USB-C opening not lining up with the socket of a board lying on the ledge.**
   Test: `test_back_usb_opening_matches_ledge` (Task 3).
4. **The light sensor hole landing behind the DCF77 board or a standoff.** It must sit at
   least 12 mm from the DCF77 board's end (x 218) and from the standoff at x 290. Test:
   `test_sensor_hole_clear_of_dcf77_and_standoff` (Task 1).
5. **Wall screws in the keyholes hitting cover features.** The 8 mm head enters the bay
   behind (115, 19.5) and (235, 19.5): no feature may sit within 10 mm of either keyhole
   centre. Covered by `test_cover_features_keep_clear` (Task 3).

---

### Task 1: Face changes (deeper bay, centred USB-C, sensor in the top wall, 8 more posts, pilot holes)

This task unblocks the full face print: rebuild and hand `out/face.3mf` to the user at the end.

**Files:**
- Modify: `clock/dims.py`: `bay`, new field `cover_t`, new property `total_depth`
- Modify: `clock/case3d.py`: `SENSOR_HOLE`, `USB_C`, and the sensor cutter in `black_body`
- Test: `tests/test_dims.py`, `tests/test_case3d.py`

**Interfaces:**
- Produces:
  - `Dims.bay == 30.0`
  - `Dims.cover_t == 3.0`
  - `Dims.total_depth -> float`, equal to `case_depth + cover_t`
  - `case3d.SENSOR_HOLE == (260.0, 6.0)`, cut through the **top** wall
  - `case3d.USB_C == (175.0, 13.0, 7.0)`
  - `Dims.pilot_d == 2.6` and `Dims.pilot_depth == 12.0`; `insert_d` and `insert_depth`
    are removed
  - `dims.INNER_POSTS` has 11 entries, the 3 old ones plus the 8 new ones, so
    `all_posts()` returns 15

- [ ] **Step 1: Update the failing tests**
  - `tests/test_dims.py`: assert `case_depth == pytest.approx(60.2)`,
    `bay == pytest.approx(30.0)`, `cover_t == pytest.approx(3.0)` and
    `total_depth == pytest.approx(63.2)`.
  - `tests/test_case3d.py`:
    - Replace `test_bottom_wall_sensor_hole` with `test_top_wall_sensor_hole`. With
      `zc = face_t + chamber_depth + plate_t + bay / 2`: the point `(260, wall / 2, zc)` is
      not inside the black body, `(230, wall / 2, zc)` is, and the old bottom position
      `(175, outer - wall / 2, zc)` is solid.
    - In `test_bottom_wall_usb_c_opening`: `(x, w, h) == (175.0, 13.0, 7.0)`. The rest is
      unchanged.
    - In `test_teardrop_tip_leaves_solid_rim`, check `(260, wall / 2, case_depth - 0.5)`
      (sensor, top wall) and `(175, outer - wall / 2, case_depth - 0.5)` (USB-C, bottom
      wall).
    - New: `test_sensor_hole_clear_of_dcf77_and_standoff`, asserting
      `218 + 12 <= SENSOR_HOLE[0] <= 290 - 12`.
    - `test_posts_have_insert_holes` becomes `test_posts_have_pilot_holes`, and
      `test_inner_posts_have_body_and_insert_hole` becomes
      `test_inner_posts_have_body_and_pilot_hole`. For every post in `all_posts()`:
      - `(px, py, wall_top - 1)` and `(px, py, wall_top - pilot_depth + 1)` are empty
      - `(px + 2.5, py, wall_top - 1)` is solid (outside the Ø2.6 hole)
      - `(px, py, wall_top - pilot_depth - 1)` is solid
    - New, in `tests/test_dims.py`: `test_new_posts_clear_letters_and_rails`. The 8 new
      posts' discs (Ø9) are ≥ 2.5 mm from `face2d.letters(DEFAULT)` and ≥ 1.5 mm from
      `backplate3d.rails(DEFAULT)`.
- [ ] **Step 2: Run them and watch them fail**
  Run: `.venv/Scripts/python -m pytest -q tests/test_dims.py tests/test_case3d.py`
  Expected: FAIL. The depth still reads 45.2, and the sensor and USB-C positions are the old
  ones.
- [ ] **Step 3: Implement**
  - `dims.py`: set `bay = 30.0`, add the field `cover_t: float = 3.0` and the property
    `total_depth`.
  - `case3d.py`:
    - `SENSOR_HOLE = (260.0, 6.0)`, with a comment saying it is in the top wall
    - `USB_C = (175.0, 13.0, 7.0)`
    - the sensor cutter becomes
      `_hole_cutter(_teardrop(x, zc, dia, d.case_depth - 1.0), d.wall + 1.0, d.wall + 2.0)`.
      It spans y −1 to wall + 1, so it cuts the top wall. The teardrop still points +z,
      which is up in print.
    - the post hole uses `pilot_d` and `pilot_depth` instead of the insert values
  - `dims.py`: the 8 new `INNER_POSTS`, plus `pilot_d` and `pilot_depth`.
- [ ] **Step 4: Run the full suite**
  Run: `.venv/Scripts/python -m pytest -q`
  Expected: all pass. A test that still pins 45.2 or x 235 is a test to update, not a
  regression.
- [ ] **Step 5: Rebuild, and check the face file**
  Run: `.venv/Scripts/python -m clock build`
  Expected: `out/face.3mf` is written, and `black_body().extents[2]` is 60.2 (check in a
  one-liner).
- [ ] **Step 6: Commit (only if the user has OK'd commits)**
  `git add clock/dims.py clock/case3d.py tests/test_dims.py tests/test_case3d.py`, then
  `git commit -m "Face: 30 mm bay, centred USB-C, sensor in the top wall, 15 posts with pilot holes"`

### Task 2: LED plate (no keyholes, centred USB-C holes)

**Files:**
- Modify: `clock/backplate.py`:
  - `USB_HOLES`
  - rename `_keyhole_shape` to `keyhole_shape`
  - empty the full plate's keyholes in `plate_layout`
  - update the comments about the keyholes and the DCF77
- Test: `tests/test_backplate.py`, `tests/test_backplate3d.py`

**Interfaces:**
- Produces:
  - `backplate.USB_HOLES == [(167.5, 344.3), (182.5, 344.3)]`
  - `backplate.keyhole_shape(cx: float, cy: float) -> Polygon`, public and used by Task 3
  - `backplate.KEYHOLES`, unchanged; it now means the cover's keyholes
  - `plate_layout(d).keyholes_xy == []` and `.keyholes == []` for the full plate

- [ ] **Step 1: Update the failing tests**
  - `test_full_plate_features`: `len(_by_class(r, "cut keyhole")) == 0`.
  - `test_usb_breakout_screw_holes`: `{(167.5, 344.3, "1.2"), (182.5, 344.3, "1.2")}`, and
    its comment now says x = 175.
- [ ] **Step 2: Run them and watch them fail**
  Run: `.venv/Scripts/python -m pytest -q tests/test_backplate.py`
  Expected: FAIL. There are still 2 keyholes, and the holes are at 227.5 and 242.5.
- [ ] **Step 3: Implement** the interface above. The SVG and the 3D plate both read from
  `plate_layout`, so they follow.
- [ ] **Step 4: Run the full suite**
  Run: `.venv/Scripts/python -m pytest -q`
  Expected: all pass.
- [ ] **Step 5: Commit (only if the user has OK'd commits)**
  `git commit -m "LED plate: keyholes move to the cover, USB-C holes centred"`

### Task 3: Back cover (`cover3d.py`, `cover.3mf`)

**Files:**
- Create: `clock/cover3d.py`
- Modify: `clock/__main__.py`: write `cover.3mf`
- Test: `tests/test_cover3d.py`, and `tests/test_build.py` (add `"cover.3mf"` to `NAMES`)

**Interfaces:**
- Consumes:
  - `backplate.keyhole_shape` and `backplate.KEYHOLES` (Task 2)
  - `dims.POSTS`, the 4 margin posts, and `Dims.pilot_d` (Task 1)
  - `case3d._solid` and `case3d._to_trimesh`
  - `Dims.case_depth` and `Dims.cover_t` (Task 1)
- Produces:
  - `cover3d.BACK_USB = (175.0, 295.0)`
  - `cover3d.FOOT_INSERTS = [(163.0, 330.0), (187.0, 330.0)]`
  - `cover3d.PERF_HOLES = [(202.5, 242.5), (267.5, 242.5), (202.5, 287.5), (267.5, 287.5)]`
  - `cover3d.LEDGE_X = (163.0, 187.0)`, `LEDGE_T = 3.0`, `LEDGE_D = 15.0`
  - `cover3d.COVER_POSTS = POSTS + [(62.5, 175.0), (287.5, 175.0)]`, the 6 tubes
  - `cover3d.cover_body(d: Dims = DEFAULT) -> trimesh.Trimesh`, in print orientation: outer
    face on the bed (z = 0), inner face at z = `cover_t`, features rising to `cover_t + 15`.
    x stays and y runs the other way: print y = 350 − face y.

Test helper, in `tests/test_cover3d.py`: `def _p(x, y, h): return [[x, 350 - y, h]]`. Here `h`
is the height above the outer face.

- [ ] **Step 1: Write the failing tests**
  - `test_cover_is_watertight_and_sized`: the body is watertight and a volume, and its
    extents are `(350, 350, cover_t + bay)` to within 1e-6, because the tubes are the
    tallest feature.
  - `test_cover_tubes`: for each tube in `COVER_POSTS`:
    - the Ø3.4 hole is empty at `h = 1.5` and at `h = cover_t + 15`
    - the tube wall at `x + 3.5` and `h = cover_t + 25` is solid
    - the tube ends at the bay: `_p(x + 3.5, y, cover_t + bay + 0.5)` is empty
  - `test_cover_holes_go_through`: at `h = 1.5`, these points are not inside:
    - the 2 keyhole centres
    - `BACK_USB`
    - `BACK_USB` ± 5 in x

    The point `_p(175, 175, 1.5)` is inside.
  - `test_back_usb_opening_matches_ledge`:
    - the ledge's top surface is at `y = BACK_USB[1] + 3.2`
    - `_p(175, BACK_USB[1] + 3.2 + 1.5, cover_t + 10)` is inside (the ledge)
    - `_p(175, BACK_USB[1] + 1.0, cover_t + 10)` is not (the board's space)
    - the M2 holes at `_p(167.5, BACK_USB[1] + 3.2 + 1.5, cover_t + 2.7)` and at x 182.5
      are not inside
    - `_p(175, BACK_USB[1] + 3.2 + 1.5, cover_t + 2.7)` is inside
  - `test_foot_bosses`: for each boss in `FOOT_INSERTS`:
    - the Ø2.6 pilot is empty at `h = 1.0` and `h = 7.5`
    - solid above the pilot at `h = cover_t + 5.5`
    - the boss wall at `x + 2.5` and `h = 5.0` is solid
  - `test_perfboard_posts`: for each hole in `PERF_HOLES`:
    - the screw hole is empty at `_p(x, y, cover_t + 3)`
    - the post at `_p(x + 2.5, y, cover_t + 3)` is solid

    The space under the board, `_p(235, 265, cover_t + 3)`, is empty.
  - `test_cover_features_keep_clear`: every point of the cover's inside features (ledge,
    bosses, posts), checked as a shapely footprint, is:
    - at least 3 mm from each `COVER_POSTS` tube (Ø9)
    - outside the DCF77 box `box(128, 7, 218, 21)`
    - at least 10 mm from each `KEYHOLES` centre
- [ ] **Step 2: Run them and watch them fail**
  Run: `.venv/Scripts/python -m pytest -q tests/test_cover3d.py`
  Expected: an import error (`clock.cover3d` doesn't exist yet), then FAIL.
- [ ] **Step 3: Implement `cover_body` and the constants**
  - Build in clock coordinates:
    - the plate: `outline − holes`, from `case_depth` to `case_depth + cover_t`
    - the features from `case_depth − 15` to `case_depth`
  - Cut the M2 holes through the ledge as cylinders along y.
  - Then turn the body over its x axis, as `backplate3d` does:
    `[[1,0,0,0],[0,-1,0,350],[0,0,-1,case_depth+cover_t],[0,0,0,1]]`.
  - The opening is a stadium shape of 13 × 7 (reuse `case3d.USB_C`'s width and height).
- [ ] **Step 4: Wire up the build.** In `__main__.build`, write
  `cover.3mf` as `write_3mf(out / "cover.3mf", "cover", [("cover", cover_body(d), a.black_tool)])`.
  It is written once, not per region. Add `"cover.3mf"` to `NAMES` in `test_build.py`.
- [ ] **Step 5: Run the full suite**
  Run: `.venv/Scripts/python -m pytest -q`
  Expected: all pass.
- [ ] **Step 6: Commit (only if the user has OK'd commits)**
  `git commit -m "Back cover: keyholes, back USB-C, foot inserts, perfboard posts"`

### Task 4: Table foot (`foot3d.py`, `foot.3mf`)

**Files:**
- Create: `clock/foot3d.py`
- Modify: `clock/__main__.py`: write `foot.3mf`
- Test: `tests/test_foot3d.py`, and `tests/test_build.py` (add `"foot.3mf"`)

**Interfaces:**
- Consumes: `cover3d.FOOT_INSERTS` (Task 3) and `Dims.outer`. The holes are Ø3.4
  clearance for M3 × 12, which cut into the cover's bosses.
- Produces:
  - `foot3d.FOOT_LEAN = 15.0`, `FOOT_W = 40.0`, `FOOT_T = 5.0`, `TONGUE_L = 40.0`,
    `SOLE_L = 70.0`, `FOOT_X0 = 155.0`, `RIB_W = 4.0`
  - `foot3d.foot_body(d: Dims = DEFAULT) -> trimesh.Trimesh`, in print orientation with the
    L profile on the bed:
    - X runs back along the table from the corner
    - Y runs up from the table
    - Z is the width, with Z = face x − `FOOT_X0`
    - the corner, where the clock's rear bottom edge sits, is at X = Y = 0
    - the tongue's inner face runs from the corner along `u = (sin 15°, cos 15°)`
    - the tongue's thickness goes along `n = (cos 15°, −sin 15°)`

The profile is the union of three parts. Extrude the first two over Z 0–40 and the rib over
Z 18–22:
- the tongue parallelogram `(0,0)`, `40u`, `40u+5n`, `5n`, clipped to Y ≥ 0
- the sole `box(0, 0, 70, 5)`
- the rib triangle `(0,0)`, `30u`, `(40,0)`

The holes are Ø3.4, along `n`, through the tongue at `20u`, at Z = x − 155 for each x in
`FOOT_INSERTS`. 20 is `outer` minus the inserts' y.

- [ ] **Step 1: Write the failing tests**
  - `test_foot_is_watertight_and_sized`: the foot is watertight. Its extents are
    `(70, 40·cos15°, 40)`, each to within 0.01.
  - `test_foot_angle_is_75_degrees`:
    - with `u` and `n` as above, `25u + 1n` (inside the tongue) at Z = 10 is inside
    - `25u − 1n` (where the clock is) is not
    - `(50, 2.5)` at Z = 10 is inside (the sole), and `(50, 6)` is not
  - `test_foot_holes_match_cover_inserts`: for each `x` in `FOOT_INSERTS`:
    - `20u + 2.5n` at `Z = x − 155` is empty
    - the same point at `Z = 14` (between a hole and the rib) is inside
- [ ] **Step 2: Run them and watch them fail**
  Run: `.venv/Scripts/python -m pytest -q tests/test_foot3d.py`
  Expected: an import error, then FAIL.
- [ ] **Step 3: Implement `foot_body`** as described above.
- [ ] **Step 4: Wire up the build.** Write `foot.3mf` with `a.black_tool` and add
  `"foot.3mf"` to `NAMES`.
- [ ] **Step 5: Run the full suite**
  Run: `.venv/Scripts/python -m pytest -q`
  Expected: all pass.
- [ ] **Step 6: Commit (only if the user has OK'd commits)**
  `git commit -m "Table foot: 15 degree lean, screws into the cover"`

### Task 5: Docs, perfboard note, and the full build

**Files:**
- Modify: `README.md`, `docs/HANDOFF.md`, and `docs/perfboard/perfboard.py` (the J1 note);
  then regenerate `docs/perfboard/perfboard.png`.

- [ ] **Step 1: README**
  - **Output list:** `cover.3mf`, `foot.3mf`.
  - **Print section:** print the cover and the foot in black PETG on tool 2. The cover goes
    outer face down. The foot goes on its side, as the files already are.
  - **Back plate section:** no keyholes; USB-C holes at x 167.5 / 182.5.
  - **Case depth:** 45.2 → 60.2 + 3 mm cover. The sensor hole moves to the top wall at
    x 260; the USB-C opening to x 175.
  - **New section "Back cover, standing and hanging":**
    - **no heat-set inserts.** Self-tapping M3 go into Ø2.6 pilot holes:
      - 9 × M3 × 10 for the LED plate
      - 6 × M3 × 45 through the cover's printed tubes and the LED plate
      - 2 × M3 × 12 for the foot
    - a second USB-C board on the ledge, with 2 × M2 screws and nuts
    - a 1N5822 diode inline at each USB-C board (VBUS → anode, cathode → 5 V bus), in
      heat-shrink
    - the perfboard on the 4 posts with M2 self-tapping screws (measure the board's holes
      before printing the cover)
    - the DS3231 on foam tape beside it
    - the BH1750 glued behind the top-wall hole
    - cables with about 20 cm of slack
    - a WiFi password label on the cover
    - hanging: the wall screws stick out about 7 mm, with no foot
    - standing: the foot with 2 × M3 × 12 cutting into the cover's bosses; leans back 15°;
      needs about 15 cm of depth
  - Replace the old wall-hanging paragraph, which said 20 mm and keyholes in the plate.
- [ ] **Step 2: HANDOFF**
  - The file table gets `cover.3mf` and `foot.3mf`.
  - Decisions get the depth, the two USB-C sockets, the sensor position and the foot.
  - Item 6: the full print can start once Task 1 is built.
  - Item 8: built.
- [ ] **Step 3: Perfboard note.** The J1 text becomes "power in, from both USB-C boards,
  each through its own 1N5822 diode". Regenerate the PNG:
  `.venv/Scripts/python docs/perfboard/perfboard.py`
- [ ] **Step 4: Full verification**
  - Run: `.venv/Scripts/python -m pytest -q`. Expected: all pass, with the count reported.
  - Run: `.venv/Scripts/python -m clock build`. Expected: `cover.3mf` and `foot.3mf` are
    listed beside the existing files.
- [ ] **Step 5: Commit (only if the user has OK'd commits)**
  `git commit -m "Docs: closed back, two USB-C inputs, foot, electronics mounting"`
