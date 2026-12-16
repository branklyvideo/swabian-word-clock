from shapely.geometry import Point, box

from clock.backplate import KEYHOLES
from clock.cover3d import (BACK_USB, COVER_POSTS, FOOT_INSERTS, LEDGE_D, PERF_HOLES, cover_body, spacers_body,
                           feature_footprints)
from clock.dims import DEFAULT as D, POSTS

T, BAY = D.cover_t, D.bay


def _p(x, y, h):
    """Face coordinates (x, y) and height h above the cover's outer face -> print coordinates."""
    return [[x, D.outer - y, h]]


def _empty(b, x, y, h):
    return not b.contains(_p(x, y, h))[0]


def test_cover_is_watertight_and_sized():
    b = cover_body()
    assert b.is_watertight and b.is_volume
    ext = b.extents
    assert abs(ext[0] - D.outer) < 1e-6 and abs(ext[1] - D.outer) < 1e-6
    assert abs(ext[2] - (T + LEDGE_D)) < 1e-6      # the USB ledge is the tallest part; no tubes


def test_cover_screws_into_separate_spacers():
    # 2026-12-14: the 30 mm tubes are separate printed spacers now, so short screws do
    b = cover_body()
    assert COVER_POSTS == POSTS + [(62.5, 175.0), (287.5, 175.0)]
    for x, y in COVER_POSTS:
        assert _empty(b, x, y, 1.5), (x, y)                                   # M3 clearance hole
        assert _empty(b, x + 3.5, y, T + 10), (x, y)                          # no tube on the cover


def test_spacers():
    s = spacers_body()
    assert s.is_watertight and s.is_volume
    parts = s.split(only_watertight=True)
    assert len(parts) == len(COVER_POSTS) == 6
    for p in parts:
        (x0, y0, z0), (x1, y1, z1) = p.bounds
        assert abs(z0) < 1e-6 and abs((z1 - z0) - BAY) < 1e-6               # exactly the bay: plate to cover
        assert abs((x1 - x0) - D.post_d) < 0.05
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for h in (1.0, D.pilot_depth - 1.0, BAY - 1.0, BAY - D.pilot_depth + 1.0):
            assert not p.contains([[cx, cy, h]])[0], h                       # pilot holes at both ends
        assert p.contains([[cx, cy, BAY / 2]])[0]                             # solid between them
        assert p.contains([[cx + 2.5, cy, 1.0]])[0]                           # wall around the pilot


def test_cover_holes_go_through():
    b = cover_body()
    for x, y in KEYHOLES:
        assert _empty(b, x, y, 1.5), (x, y)
    ux, uy = BACK_USB
    for dx in (0.0, -5.0, 5.0):
        assert _empty(b, ux + dx, uy, 1.5), dx
    assert not _empty(b, 175, 175, 1.5)


def test_back_usb_opening_matches_ledge():
    # the breakout lies on the ledge; its socket centre is 3.2 mm above the ledge (1.6 PCB + half socket)
    b = cover_body()
    ux, uy = BACK_USB
    top = uy + 3.2
    assert not _empty(b, ux, top + 1.5, T + 10)          # the ledge
    assert _empty(b, ux, uy + 1.0, T + 10)               # room for the board above it
    for hx in (167.0, 183.0):                            # M3 holes, 16 mm apart, 5.0 mm from the inner face
        assert _empty(b, hx, top + 1.5, T + 5.0), hx
        assert _empty(b, hx + 1.4, top + 1.5, T + 5.0), hx  # wide enough for M3
    assert not _empty(b, ux, top + 1.5, T + 5.0)


def test_foot_bosses():
    b = cover_body()
    for x, y in FOOT_INSERTS:
        assert _empty(b, x, y, 1.0) and _empty(b, x, y, 7.5), (x, y)   # 2.6 mm pilot from the outside
        assert not _empty(b, x, y, T + 5.5), (x, y)                    # closed above the pilot
        assert not _empty(b, x + 2.5, y, 5.0), (x, y)                  # boss wall


def test_perfboard_holes_match_measured_board():
    xs = sorted({x for x, _ in PERF_HOLES})
    ys = sorted({y for _, y in PERF_HOLES})
    assert len(PERF_HOLES) == 4 and len(xs) == 2 and len(ys) == 2
    assert xs[1] - xs[0] == 66.0 and ys[1] - ys[0] == 44.0          # measured 2026-12-16
    assert (xs[0] + xs[1]) / 2 == 235.0 and (ys[0] + ys[1]) / 2 == 265.0   # board stays centred


def test_perfboard_posts():
    b = cover_body()
    for x, y in PERF_HOLES:
        assert _empty(b, x, y, T + 3), (x, y)            # M2 self-tapping hole
        assert not _empty(b, x + 2.5, y, T + 3), (x, y)  # post
    assert _empty(b, 235, 265, T + 3)                    # open under the board


def test_cover_features_keep_clear():
    f = feature_footprints()
    assert f.area > 0
    for x, y in COVER_POSTS:
        assert f.distance(Point(x, y).buffer(D.post_d / 2, 64)) >= 3.0, (x, y)
    assert not f.intersects(box(128, 7, 218, 21))        # DCF77 rod and board on the LED plate
    for x, y in KEYHOLES:                                # the wall screw's head enters the bay here
        assert f.distance(Point(x, y)) >= 10.0, (x, y)


def test_cover_screw_heads_sit_flush():
    # countersunk M3 x 45 (DIN 965 / ISO 7046, head 5.5 mm, 90 deg): the heads may not stand
    # proud of the outer face, or the clock rests on six screw heads instead of hanging flat
    b = cover_body()
    for x, y in COVER_POSTS:
        assert _empty(b, x + 2.5, y, 0.3), (x, y)          # inside the 90 deg cone near the surface
        assert not _empty(b, x + 2.5, y, 2.5), (x, y)      # below the cone: solid around the 3.4 hole
        assert not _empty(b, x + 3.4, y, 0.3), (x, y)      # the cone stays within 6.3 mm
