import xml.etree.ElementTree as ET
from clock.backplate import backplate_svg
from clock.dims import DEFAULT, all_posts
from clock.leds import TEST_REGION, build_leds, led_map

SVG = "{http://www.w3.org/2000/svg}"


def _root(**kw):
    return ET.fromstring(backplate_svg(**kw))


def _by_class(root, cls):
    return [e for e in root.iter() if e.get("class") == cls]


def test_size_in_mm():
    r = _root()
    assert r.get("width") == "343.5mm" and r.get("height") == "343.5mm"
    assert r.get("viewBox") == "3.25 3.25 343.5 343.5"


def test_led_ticks_match_led_map():
    ticks = sorted(round(float(e.get("x1")), 2) for e in _root().iter() if "led-tick" in (e.get("class") or ""))
    assert ticks == sorted(round(l.x, 2) for l in build_leds() if l.row is not None)


def test_ticks_are_vertical_and_above_strip():
    d = DEFAULT
    expected = {(round(row_y - d.strip_w / 2 - 3, 2), round(row_y - d.strip_w / 2 - 0.5, 2))
                for row_y in (d.row_center_y(r) for r in range(12))}
    got = set()
    for e in _by_class(_root(), "score led-tick"):
        assert e.get("x1") == e.get("x2")
        got.add((round(float(e.get("y1")), 2), round(float(e.get("y2")), 2)))
    assert got == expected


def test_post_holes_match_posts():
    holes = {(round(float(c.get("cx")), 2), round(float(c.get("cy")), 2))
             for c in _root().iter(SVG + "circle") if c.get("class") == "cut post"}
    assert holes == {(round(x, 2), round(y, 2)) for x, y in all_posts()}


def test_layer_colors_and_attributes():
    for e in _root().iter():
        cls = e.get("class") or ""
        if cls.startswith("cut"):
            assert e.get("stroke") == "#FF0000"
        if cls.startswith("score"):
            assert e.get("stroke") == "#0000FF"
        if cls:
            assert e.get("stroke-width") == "0.1" and e.get("fill") == "none"


def test_full_plate_features():
    r = _root()
    assert len(_by_class(r, "cut wire")) == 24
    assert len(_by_class(r, "cut dot")) == 4
    assert len(_by_class(r, "cut keyhole")) == 0      # 2026-12-12: the keyholes moved to the back cover
    assert len(_by_class(r, "score arrow")) == 12
    assert len(_by_class(r, "score strip")) == 12


def test_strips_match_led_map():
    m = led_map(build_leds())
    rects = _by_class(_root(), "score strip")
    got = sorted((round(float(e.get("x")), 2), round(float(e.get("x")) + float(e.get("width")), 2)) for e in rects)
    assert got == sorted((round(row["strip_start_x"], 2), round(row["strip_end_x"], 2)) for row in m["rows"])


def test_test_plate():
    r = _root(region=TEST_REGION)
    assert len(_by_class(r, "score strip")) == len(TEST_REGION.rows)
    assert len(_by_class(r, "score arrow")) == len(TEST_REGION.rows)
    assert len(_by_class(r, "cut wire")) == 2 * len(TEST_REGION.rows)
    assert not _by_class(r, "cut post") and not _by_class(r, "cut dot") and not _by_class(r, "cut keyhole")
    assert {e.get("r") for e in _by_class(r, "cut wire")} == {"2"}
    # region grid starts at x = 12.5 + 3 * 25 = 87.5, grown by 5.75
    assert r.get("viewBox").split(" ")[0] == "81.75"
    ticks = sorted(round(float(e.get("x1")), 2) for e in r.iter() if "led-tick" in (e.get("class") or ""))
    assert ticks == sorted(round(l.x, 2) for l in build_leds(region=TEST_REGION))


def test_wire_holes_clear_of_strips():
    for kw in ({}, {"region": TEST_REGION}):
        r = _root(**kw)
        strips = [(float(e.get("x")), float(e.get("y")), float(e.get("x")) + float(e.get("width")),
                   float(e.get("y")) + float(e.get("height"))) for e in _by_class(r, "score strip")]
        for c in _by_class(r, "cut wire"):
            cx, cy, rad = float(c.get("cx")), float(c.get("cy")), float(c.get("r"))
            for x0, y0, x1, y1 in strips:
                dx = max(x0 - cx, 0, cx - x1)
                dy = max(y0 - cy, 0, cy - y1)
                assert (dx * dx + dy * dy) ** 0.5 > rad


def test_usb_breakout_screw_holes():
    # the lonely binary USB-C board (24.2 x 19.2 mm, measured 2026-12-14) lies on the plate, socket
    # front against the bottom wall at x = 175 (centred); its two holes are 16 mm apart, their centres
    # 5.0 mm behind the socket front -> M3 clearance holes
    holes = {(round(float(c.get("cx")), 2), round(float(c.get("cy")), 2), c.get("r"))
             for c in _root().iter("{http://www.w3.org/2000/svg}circle") if c.get("class") == "cut usb"}
    assert holes == {(167.0, 342.0, "1.7"), (183.0, 342.0, "1.7")}
    assert not [c for c in _root(region=TEST_REGION).iter() if c.get("class") == "cut usb"]


def test_dcf77_zip_tie_slots():
    # DCF77 antenna (60 x 10 mm rod, centre line y = 14, x 128..188) and its 25 x 11.5 mm board
    # (x 193..218) lie in the top margin; two zip-tie slots per strap
    slots = sorted((round(float(p.get("data-x")), 2), round(float(p.get("data-y")), 2))
                   for p in _root().iter() if p.get("class") == "cut tie")
    assert slots == [(140.0, 7.0), (140.0, 21.0), (176.0, 7.0), (176.0, 21.0), (205.5, 6.25), (205.5, 21.75)]
    assert not [p for p in _root(region=TEST_REGION).iter() if p.get("class") == "cut tie"]
