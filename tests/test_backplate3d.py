from shapely.geometry import Point, box

from clock.backplate import plate_layout
from clock.backplate3d import (ENGRAVE, RAIL_CLEAR, RAIL_END_FREE, RAIL_H, RAIL_LED_GAP, RAIL_W,
                               RAIL_WALL_GAP, backplate_body, rails)
from clock.case3d import _geoms
from clock.dims import DEFAULT as D, all_posts
from clock.leds import TEST_REGION, build_leds

REGIONS = (None, TEST_REGION)


def _flip_y(lay, y):
    """Printed LED side up = the plate turned over its x axis: y runs the other way."""
    return lay.y0 + lay.y1 - y


def _rail_zone(yc, x0, x1):
    """Both rails of one strip and the channel between them, nothing of the neighbouring rows."""
    return box(x0, yc - 8.0, x1, yc + 8.0)


def test_plate_is_watertight_and_plate_sized():
    for region in REGIONS:
        lay, b = plate_layout(D, region), backplate_body(D, region)
        assert b.is_watertight and b.is_volume
        ext = b.extents
        assert abs(ext[0] - (lay.x1 - lay.x0)) < 1e-6 and abs(ext[1] - (lay.y1 - lay.y0)) < 1e-6
        assert abs(ext[2] - (D.plate_t + RAIL_H)) < 1e-6
    assert abs(backplate_body().extents[0] - 343.5) < 1e-6


def test_rails_run_along_both_strip_edges():
    for region in REGIONS:
        lay, r = plate_layout(D, region), rails(D, region)
        inner = D.strip_w / 2 + RAIL_CLEAR
        for sx0, sy0, sx1, sy1 in lay.strips:
            yc = (sy0 + sy1) / 2
            assert r.intersection(box(sx0, yc - inner, sx1, yc + inner)).area < 1e-9   # the strip lies free
            for y0, y1 in ((yc - inner - RAIL_W, yc - inner), (yc + inner, yc + inner + RAIL_W)):
                edge = box(sx0, y0, sx1, y1)
                assert r.intersection(edge).area > 0.5 * edge.area                    # a rail along most of it
            assert abs(r.intersection(_rail_zone(yc, sx0, sx1)).area
                       - r.intersection(box(sx0, yc - inner - RAIL_W, sx1, yc + inner + RAIL_W)).area) < 1e-9


def test_rails_keep_clear_of_the_walls():
    for region in REGIONS:
        walls = _geoms(D, region)[3]
        assert rails(D, region).distance(walls) >= RAIL_WALL_GAP - 1e-3


def test_rails_have_a_gap_beside_every_led():
    for region in REGIONS:
        r = rails(D, region)
        for l in build_leds(D, region):
            if l.row is None:
                continue
            yc = D.row_center_y(l.row)
            gap = _rail_zone(yc, l.x - RAIL_LED_GAP / 2 + 1e-3, l.x + RAIL_LED_GAP / 2 - 1e-3)
            assert r.intersection(gap).area < 1e-9


def test_rails_leave_the_strip_ends_free_for_wires():
    for region in REGIONS:
        lay, r = plate_layout(D, region), rails(D, region)
        for sx0, sy0, sx1, sy1 in lay.strips:
            yc = (sy0 + sy1) / 2
            assert r.intersection(_rail_zone(yc, sx0 - 5.0, sx0 + RAIL_END_FREE - 1e-3)).area < 1e-9
            assert r.intersection(_rail_zone(yc, sx1 - RAIL_END_FREE + 1e-3, sx1 + 5.0)).area < 1e-9


def test_rails_keep_clear_of_holes_and_posts():
    for region in REGIONS:
        lay, r = plate_layout(D, region), rails(D, region)
        for x, y, dia in lay.wires:
            assert r.distance(Point(x, y)) >= dia / 2 + 0.5 - 1e-3
        for x, y in lay.posts:
            assert r.distance(Point(x, y)) >= D.post_d / 2 + 0.5 - 1e-3


def test_rails_stand_on_the_led_side():
    lay, b, r = plate_layout(D), backplate_body(D), rails(D)
    px, py = r.geoms[0].representative_point().coords[0]
    top = D.plate_t
    assert b.contains([[px, _flip_y(lay, py), top + RAIL_H / 2]])[0]           # the rail
    yc = next((s[1] + s[3]) / 2 for s in lay.strips if abs((s[1] + s[3]) / 2 - py) < 8.0 and s[0] < px < s[2])
    assert not b.contains([[px, _flip_y(lay, yc), top + RAIL_H / 2]])[0]       # the strip channel stays open
    assert b.contains([[px, _flip_y(lay, yc), top - ENGRAVE - 0.3]])[0]       # plate under the channel


def test_led_ticks_are_grooves_on_the_top():
    lay, b = plate_layout(D), backplate_body(D)
    l = next(l for l in build_leds(D) if l.row is not None)
    y = D.row_center_y(l.row) - D.strip_w / 2 - 1.75          # middle of the tick
    top, bottom = D.plate_t, 0.0
    assert not b.contains([[l.x, _flip_y(lay, y), top - ENGRAVE / 2]])[0]      # groove in the LED side
    assert b.contains([[l.x, _flip_y(lay, y), top - ENGRAVE - 0.3]])[0]       # solid below the groove
    assert b.contains([[l.x, _flip_y(lay, y), bottom + 0.2]])[0]              # nothing on the back side


def test_holes_go_through():
    lay, b = plate_layout(D), backplate_body(D)
    for x, y in all_posts():
        assert not b.contains([[x, _flip_y(lay, y), D.plate_t / 2]])[0]
    for x, y in lay.keyholes_xy:
        assert not b.contains([[x, _flip_y(lay, y), D.plate_t / 2]])[0]
    for x, y in lay.usb_holes:
        assert not b.contains([[x, _flip_y(lay, y), D.plate_t / 2]])[0]
    x, y, _ = lay.wires[0]
    assert not b.contains([[x, _flip_y(lay, y), D.plate_t / 2]])[0]


def test_zip_tie_slots_go_through():
    lay, b = plate_layout(D), backplate_body(D)
    assert len(lay.ties) == 6
    for x, y in lay.ties:
        assert not b.contains([[x, _flip_y(lay, y), D.plate_t / 2]])[0]


def test_power_runner_grooves():
    # 5 V runner along the left side channel, GND runner along the right one, pressed into
    # grooves in the LED side; each groove ends in the bottom wire hole, where J3's wire comes up
    from clock.backplate3d import RUNNER_D, RUNNER_X
    lay, b = plate_layout(D), backplate_body(D)
    top = D.plate_t
    for x in RUNNER_X:
        for y in (40.0, 150.0, 250.0, 310.0):
            assert not b.contains([[x, _flip_y(lay, y), top - RUNNER_D / 2]])[0], (x, y)   # groove
            assert b.contains([[x, _flip_y(lay, y), top - RUNNER_D - 0.4]])[0], (x, y)     # its floor
        assert b.contains([[x, _flip_y(lay, 20.0), top - RUNNER_D / 2]])[0], x              # not up at the corner dots
        bottom = max(y for wx, y, _ in lay.wires if abs(wx - x) < 5)
        assert not b.contains([[x, _flip_y(lay, bottom - 4.0), top - RUNNER_D / 2]])[0], x  # reaches the hole
    lip = 3.25 + 0.5                                                                         # plate edge keeps a lip
    assert b.contains([[lip, _flip_y(lay, 150.0), top - RUNNER_D / 2]])[0]


def test_test_plate_has_no_runner_grooves():
    from clock.backplate3d import RUNNER_D
    lay, b = plate_layout(D, TEST_REGION), backplate_body(D, TEST_REGION)
    x = lay.x0 + 2.5
    y = (lay.y0 + lay.y1) / 2
    assert b.contains([[x, _flip_y(lay, y), D.plate_t - RUNNER_D / 2]])[0]


def test_spacer_screws_sit_flush_on_the_led_side():
    # the 6 spacers are screwed on from the LED side with countersunk M3 x 8: the heads must sit
    # flush, because the case posts rest on the plate right there
    from clock.cover3d import COVER_POSTS
    lay, b = plate_layout(D), backplate_body(D)
    top = D.plate_t
    for x, y in COVER_POSTS:
        assert not b.contains([[x + 2.5, _flip_y(lay, y), top - 0.3]])[0], (x, y)   # countersink
        assert b.contains([[x + 2.5, _flip_y(lay, y), top - 2.5]])[0], (x, y)       # below it: plain hole
    others = [p for p in all_posts() if p not in COVER_POSTS]
    for x, y in others:
        assert b.contains([[x + 2.5, _flip_y(lay, y), top - 0.3]])[0], (x, y)       # no countersink there
