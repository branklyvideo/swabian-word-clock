import warnings
import pytest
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


@pytest.mark.filterwarnings("ignore::RuntimeWarning")  # trimesh divides by the volume of an empty intersection
def test_bodies_do_not_overlap():
    assert black_body().intersection(white_body()).volume < 1.0


def test_white_body_matches_2d_letters():
    sec = white_body().section(plane_origin=[0, 0, D.face_t / 2], plane_normal=[0, 0, 1])
    planar, T = sec.to_2D()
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


def test_top_wall_sensor_hole():
    # 2026-12-12: the light sensor looks up through the top wall, so a table can't cover it
    b = black_body()
    zc = D.face_t + D.chamber_depth + D.plate_t + D.bay / 2
    assert not b.contains([[260, D.wall / 2, zc]])[0]
    assert b.contains([[230, D.wall / 2, zc]])[0]
    assert b.contains([[175, D.outer - D.wall / 2, zc]])[0]      # the old bottom position is closed


def test_sensor_hole_clear_of_dcf77_and_standoff():
    from clock.case3d import SENSOR_HOLE
    assert 218 + 12 <= SENSOR_HOLE[0] <= 290 - 12     # DCF77 board ends at x 218, cover tube at x 290


def test_bottom_wall_usb_c_opening():
    # 13 x 7 mm, room for a USB-C plug's overmold; centred 3.2 mm behind the back plate, where the
    # socket of a 20 x 15 mm breakout lying flat on the plate sits (1.6 mm PCB + half the 3.2 mm socket)
    from clock.case3d import USB_C
    b = black_body()
    x, w, h = USB_C
    assert (x, w, h) == (175.0, 13.0, 7.0)
    zc = D.face_t + D.chamber_depth + D.plate_t + 3.2
    y = D.outer - D.wall / 2
    for dx, dz in ((0, 0), (-6.0, 0), (6.0, 0), (0, 3.2), (0, -3.2)):
        assert not b.contains([[x + dx, y, zc + dz]])[0], (dx, dz)
    for dx, dz in ((-7.5, 0), (7.5, 0), (0, 4.5)):
        assert b.contains([[x + dx, y, zc + dz]])[0], (dx, dz)


def test_posts_have_pilot_holes():
    # every post takes a self-tapping M3 in a 2.6 mm pilot hole, 12 mm deep
    from clock.dims import all_posts
    b = black_body()
    wall_top = D.face_t + D.chamber_depth
    for px, py in all_posts():
        assert not b.contains([[px, py, wall_top - 1]])[0], (px, py)
        assert not b.contains([[px, py, wall_top - D.pilot_depth + 1]])[0], (px, py)
        assert b.contains([[px + 2.5, py, wall_top - 1]])[0], (px, py)
        assert b.contains([[px, py, wall_top - D.pilot_depth - 1]])[0], (px, py)


def test_inner_posts_have_body_and_pilot_hole():
    from clock.dims import INNER_POSTS
    b = black_body()
    wall_top = D.face_t + D.chamber_depth
    for px, py in INNER_POSTS:
        assert not b.contains([[px, py, wall_top - 1]])[0]
        assert b.contains([[px + 3.5, py, wall_top - 1]])[0]
        assert b.contains([[px, py, wall_top - D.pilot_depth - 1]])[0]
    tb = black_body(region=TEST_REGION)
    assert tb.volume < black_body().volume


def test_diffuser_covers_dead_cells():
    import dataclasses
    dd = dataclasses.replace(D, diffuser_t=0.4)
    x0, y0, x1, y1 = D.cell_rect(9, 5)    # dead filler cell, inside the test region
    pt = [[(x0 + x1) / 2, (y0 + y1) / 2, D.face_t + 0.2]]
    assert white_body(dd).contains(pt)[0]
    assert white_body(dd, TEST_REGION).contains(pt)[0]
    assert not white_body(dataclasses.replace(D, diffuser_t=0.0)).contains(pt)[0]


def test_teardrop_tip_leaves_solid_rim():
    b = black_body()
    assert b.contains([[260.0, D.wall / 2, D.case_depth - 0.5]])[0]          # sensor, top wall
    assert b.contains([[175.0, D.outer - D.wall / 2, D.case_depth - 0.5]])[0]  # USB-C, bottom wall


def test_diffuser_layer_for_case_and_test_piece():
    import dataclasses
    dd = dataclasses.replace(D, diffuser_t=0.4)
    for region in (None, TEST_REGION):
        w, k = white_body(dd, region), black_body(dd, region)
        assert w.is_watertight and w.is_volume
        assert abs(w.bounds[1][2] - (dd.face_t + dd.diffuser_t)) < 1e-6
        assert w.volume > white_body(dataclasses.replace(D, diffuser_t=0.0), region).volume + 100
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            assert k.intersection(w).volume < 1.0


def test_test_piece_edges_are_notched_on_every_row():
    # the strip runs under the test piece's own outer wall, so that wall needs a notch on every row
    wall_top = D.face_t + D.chamber_depth
    b = black_body(region=TEST_REGION)
    for col_edge in (TEST_REGION.cols.start, TEST_REGION.cols.stop):
        x = D.grid_x0 + col_edge * D.pitch_x
        for r in TEST_REGION.rows:
            y = D.row_center_y(r)
            assert not b.contains([[x, y, wall_top - D.notch_h / 2]])[0], (col_edge, r)
            assert b.contains([[x, y, D.face_t + 5]])[0], (col_edge, r)
