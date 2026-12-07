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

def test_indices_match_position_and_dots_used():
    for leds in (build_leds(), build_leds(region=TEST_REGION)):
        assert [l.index for l in leds] == list(range(len(leds)))
    dots = build_leds()[-4:]
    assert all(l.used and l.weight == 255 and l.row is None and l.chamber_id is None for l in dots)

def test_test_region_matches_full_grid():
    full = {(l.row, round(l.x, 6)): l for l in build_leds() if l.row is not None}
    t = build_leds(region=TEST_REGION)
    assert t and all(l.row in (9, 10, 11) and l.key not in ("D1", "D2", "D3", "D4") for l in t)
    for l in t:
        f = full[(l.row, round(l.x, 6))]
        assert (f.used, f.weight, f.chamber_id) == (l.used, l.weight, l.chamber_id)
    assert D.grid_x0 < min(l.x for l in t) and max(l.x for l in t) < D.grid_x0 + 7 * D.pitch_x
    m = led_map(t)["rows"]
    assert [r["direction"] for r in m] == ["LR", "RL", "LR"]
