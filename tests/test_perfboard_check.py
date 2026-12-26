"""The perfboard's wiring rules, on tiny hand-made boards."""
from clock.perfboard import Part, Pin, Wire, dip14, esp32c3_supermini
from clock.perfboard_check import check, crossings


def one(ref, hole, net):
    c, r = hole
    return Part(ref, "pin", (Pin(ref, hole, net),), (c - .3, r - .3, c + .3, r + .3), 1)


def bare(net, *pts):
    return Wire(tuple(pts), net, True, 5)


def ins(net, *pts):
    return Wire(tuple(pts), net, False, 7)


def has(msgs, word):
    return any(word in m for m in msgs)


def test_clean_board_passes():
    parts = [one("A1", (2, 2), "A"), one("A2", (6, 2), "A")]
    assert check(parts, [bare("A", (2, 2), (6, 2))]) == []


def test_diagonal_wire():
    parts = [one("A1", (2, 2), "A"), one("A2", (6, 4), "A")]
    assert has(check(parts, [bare("A", (2, 2), (6, 4))]), "diagonal")


def test_insulated_two_bends():
    parts = [one("A1", (2, 2), "A"), one("A2", (6, 6), "A")]
    msgs = check(parts, [ins("A", (2, 2), (4, 2), (4, 6), (6, 6))])
    assert has(msgs, "bends")


def test_bare_nets_share_hole():
    parts = [one("A1", (2, 4), "A"), one("A2", (6, 4), "A"), one("B1", (4, 2), "B"), one("B2", (4, 6), "B")]
    msgs = check(parts, [bare("A", (2, 4), (6, 4)), bare("B", (4, 2), (4, 6))])
    assert has(msgs, "short")


def test_bare_over_foreign_pin():
    for other in ("B", None):
        parts = [one("A1", (2, 2), "A"), one("A2", (6, 2), "A"), one("X", (4, 2), other)]
        assert has(check(parts, [bare("A", (2, 2), (6, 2))]), "short")


def test_insulated_end_not_on_net():
    parts = [one("A1", (2, 2), "A"), one("A2", (6, 2), "A"), one("B1", (6, 5), "B")]
    wires = [bare("A", (2, 2), (6, 2))]
    assert has(check(parts, wires + [ins("A", (2, 2), (2, 8))]), "dangling")
    assert has(check(parts, wires + [ins("A", (2, 2), (2, 5), (6, 5))]), "short")


def test_insulated_end_on_bare_wire_of_its_net_is_fine():
    parts = [one("A1", (2, 2), "A"), one("A2", (6, 2), "A"), one("A3", (4, 6), "A")]
    assert check(parts, [bare("A", (2, 2), (6, 2)), ins("A", (4, 6), (4, 2))]) == []


def test_net_split():
    msgs = check([one("A1", (2, 2), "A"), one("A2", (6, 2), "A")], [])
    assert has(msgs, "not connected") and has(msgs, "A")


def test_outside_grid():
    assert has(check([one("A1", (24, 2), "A")], []), "outside")


def test_pins_share_hole():
    assert has(check([one("A1", (2, 2), "A"), one("A2", (2, 2), "A")], []), "share")


def test_bodies_overlap():
    a = Part("P", "x", (Pin("1", (2, 2), None),), (1, 1, 5, 5), 1)
    b = Part("Q", "x", (Pin("1", (6, 6), None),), (4, 4, 8, 8), 1)
    assert has(check([a, b], []), "overlap")


def test_touching_bodies_are_fine():
    a = Part("P", "x", (Pin("1", (2, 2), None),), (1, 1, 4, 4), 1)
    b = Part("Q", "x", (Pin("1", (6, 6), None),), (4, 4, 8, 8), 1)
    assert check([a, b], []) == []


def test_body_hits_mounting_hole():
    p = Part("P", "x", (Pin("1", (23, 1), None),), (22.5, -0.5, 24.0, 1.5), 1)
    assert has(check([p], []), "mounting hole")


def test_body_off_board():
    p = Part("P", "x", (Pin("1", (23, 8), None),), (22.5, 7.5, 25.6, 8.5), 1)
    assert has(check([p], []), "off the board")


def test_crossings():
    parts = [one("S1", (1, 5), "S"), one("S2", (5, 5), "S"), one("A1", (3, 2), "A"), one("A2", (3, 8), "A")]
    wires = [bare("A", (3, 2), (3, 8)), ins("S", (1, 5), (5, 5))]
    assert check(parts, wires) == []
    assert crossings(parts, wires) == [(3, 5)]


def test_esp_pin_order():
    esp = esp32c3_supermini(2, 3, {}, 3)
    at = {p.name: p.hole for p in esp.pins}
    assert at["IO5"] == (2, 3) and at["IO21"] == (2, 10)
    assert at["5V"] == (8, 3) and at["IO0"] == (8, 10)
    assert [p.name for p in esp.pins if p.hole[0] == 2] == ["IO5", "IO6", "IO7", "IO8", "IO9", "IO10", "IO20", "IO21"]
    assert [p.name for p in esp.pins if p.hole[0] == 8] == ["5V", "GND", "3V3", "IO4", "IO3", "IO2", "IO1", "IO0"]
    assert esp.body[1] < 3 - 1  # the USB end reaches above the top pin row
    assert all(p.net is None for p in esp.pins)


def test_dip14_numbering():
    up = {int(p.name.split()[0]): p.hole for p in dip14("U2", (12, 4), "u", {}, 2).pins}
    assert (up[1], up[7], up[8], up[14]) == ((12, 4), (12, 10), (15, 10), (15, 4))
    left = {int(p.name.split()[0]): p.hole for p in dip14("U2", (10, 9), "l", {}, 2).pins}
    assert (left[1], left[7], left[8], left[14]) == ((10, 9), (16, 9), (16, 6), (10, 6))
    names = [p.name for p in dip14("U2", (12, 4), "u", {}, 2).pins]
    assert "1 1OE" in names and "12 4A" in names and "14 VCC" in names and "7 GND" in names
