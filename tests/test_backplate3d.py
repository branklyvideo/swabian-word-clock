from clock.backplate import plate_layout
from clock.backplate3d import ENGRAVE, backplate_body
from clock.dims import DEFAULT as D, all_posts
from clock.leds import TEST_REGION, build_leds


def _flip_y(lay, y):
    """Printed LED side up = the plate turned over its x axis: y runs the other way."""
    return lay.y0 + lay.y1 - y


def test_plate_is_watertight_and_plate_sized():
    for region in (None, TEST_REGION):
        lay, b = plate_layout(D, region), backplate_body(D, region)
        assert b.is_watertight and b.is_volume
        ext = b.extents
        assert abs(ext[0] - (lay.x1 - lay.x0)) < 1e-6 and abs(ext[1] - (lay.y1 - lay.y0)) < 1e-6
        assert abs(ext[2] - D.plate_t) < 1e-6
    assert abs(backplate_body().extents[0] - 343.5) < 1e-6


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
