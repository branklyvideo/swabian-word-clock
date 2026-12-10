import pytest
from clock.dims import DEFAULT, INNER_POSTS, POSTS, all_posts, dot_centers


def test_derived_values():
    assert DEFAULT.case_depth == pytest.approx(45.2)


def test_face_matches_sample_9():
    # 2026-12-10: the 2.2 mm face + 0.4 mm clear backing (sample 9) closed the pinholes
    assert DEFAULT.face_t == pytest.approx(2.2)
    assert DEFAULT.diffuser_t == pytest.approx(0.4)
    assert DEFAULT.notch_w == pytest.approx(13.0)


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
    assert INNER_POSTS == [(162.5, 225.0), (150.0, 275.0), (312.5, 50.0)]
    assert all_posts() == POSTS + INNER_POSTS and len(all_posts()) == 7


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
        assert not foot.intersects(walls), (x, y)
        assert not any(foot.intersects(s) for s in strips), (x, y)
        assert not any(foot.intersects(c) and foot.intersection(c).area > 1e-9 for c in lit), (x, y)
