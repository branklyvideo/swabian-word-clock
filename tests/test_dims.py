import pytest
from clock.dims import DEFAULT, INNER_POSTS, POSTS, all_posts, dot_centers


NEW_POSTS = [(62.5, 75.0), (187.5, 75.0), (287.5, 75.0), (62.5, 175.0), (187.5, 175.0),
             (287.5, 175.0), (62.5, 275.0), (287.5, 275.0)]


def test_derived_values():
    # 2026-12-12: bay 15 -> 30 mm and a 3 mm back cover, so the clock can stand on a table
    assert DEFAULT.bay == pytest.approx(30.0)
    assert DEFAULT.case_depth == pytest.approx(60.2)
    assert DEFAULT.cover_t == pytest.approx(3.0)
    assert DEFAULT.total_depth == pytest.approx(63.2)


def test_posts_take_self_tapping_m3():
    # no heat-set inserts: M3 screws cut their own thread in a 2.6 mm pilot hole
    assert DEFAULT.pilot_d == pytest.approx(2.6)
    assert DEFAULT.pilot_depth == pytest.approx(12.0)
    assert not hasattr(DEFAULT, "insert_d") and not hasattr(DEFAULT, "insert_depth")


def test_face_matches_sample_9():
    # 2026-12-10: the 2.2 mm face + 0.4 mm clear backing (sample 9) closed the pinholes
    assert DEFAULT.face_t == pytest.approx(2.2)
    assert DEFAULT.diffuser_t == pytest.approx(0.4)
    assert DEFAULT.strip_w == pytest.approx(10.0)      # the BTF-LIGHTING WS2812B IP30 strip
    assert DEFAULT.notch_w == pytest.approx(11.0)


def test_cell_geometry():
    assert DEFAULT.cell_rect(0, 0) == (12.5, 25.0, 37.5, 50.0)
    assert DEFAULT.cell_rect(11, 12) == (312.5, 300.0, 337.5, 325.0)
    assert DEFAULT.row_center_y(0) == 37.5


def test_dots_and_posts():
    d = dot_centers(DEFAULT)
    assert d == {"D1": (12.5, 12.5), "D2": (337.5, 12.5),
                 "D3": (337.5, 337.5), "D4": (12.5, 337.5)}
    assert len(POSTS) == 4


def test_inner_posts():
    assert INNER_POSTS == [(162.5, 225.0), (150.0, 275.0), (312.5, 50.0)] + NEW_POSTS
    assert all_posts() == POSTS + INNER_POSTS and len(all_posts()) == 15


def test_new_posts_clear_letters_and_rails():
    # the 8 posts added 2026-12-12 sit on row lines between letters, inside lit chambers too:
    # their shadow falls on black face, so they only have to keep off the letters and the strips
    from shapely.geometry import Point
    from clock import face2d as F
    from clock.backplate3d import rails
    glyphs, rl = F.letters(DEFAULT), rails(DEFAULT)
    for x, y in NEW_POSTS:
        disc = Point(x, y).buffer(DEFAULT.post_d / 2, 64)
        assert disc.distance(glyphs) >= 2.5, (x, y)
        assert disc.distance(rl) >= 1.5, (x, y)


def test_posts_clear_of_walls_strips_and_lit_cells():
    from shapely.geometry import Point, box
    from clock import face2d as F, layout as L
    from clock.leds import build_leds, led_map
    d = DEFAULT
    walls = F.walls(d)
    strips = [box(r["strip_start_x"], d.row_center_y(r["row"]) - d.strip_w / 2,
                  r["strip_end_x"], d.row_center_y(r["row"]) + d.strip_w / 2)
              for r in led_map(build_leds(d), d)["rows"]]
    lit = [box(*d.cell_rect(c.row, c.col)) for c in L.cells() if L.chamber_of(c.row, c.col).key is not None]
    for x, y in all_posts():
        foot = Point(x, y).buffer(d.post_d / 2, 64)
        assert not any(foot.intersects(s) for s in strips), (x, y)
        if (x, y) in NEW_POSTS:      # these may stand on a wall and in a lit cell's corner
            continue
        assert not foot.intersects(walls), (x, y)
        assert not any(foot.intersects(c) and foot.intersection(c).area > 1e-9 for c in lit), (x, y)
