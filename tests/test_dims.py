import pytest
from clock.dims import DEFAULT, POSTS, dot_centers


def test_derived_values():
    assert DEFAULT.case_depth == pytest.approx(44.2)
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
