from shapely.geometry import box, LineString
from clock import face2d as F, layout as L
from clock.dims import DEFAULT as D, Dims


def _glyph(row, col):
    return F.letters(D).intersection(box(*D.cell_rect(row, col)))


def test_front_reads_unmirrored():
    g = _glyph(9, 3)                      # the "L" of ALLES
    x0, y0, x1, y1 = g.bounds
    w, h = x1 - x0, y1 - y0
    assert g.intersection(box(x0 + 0.6 * w, y1 - 0.2 * h, x1, y1)).area > 0      # foot bottom-right
    assert g.intersection(box(x0 + 0.6 * w, y0, x1, y0 + 0.5 * h)).area == 0     # nothing top-right
    assert g.intersection(box(x0, y0, x0 + 0.3 * w, y1)).area > 0.4 * g.area     # stem on the left


def test_glyphs_stay_off_the_walls():
    for c in L.cells():
        x0, y0, x1, y1 = D.cell_rect(c.row, c.col)
        assert box(x0 + 1.5, y0 + 1.5, x1 - 1.5, y1 - 1.5).contains(_glyph(c.row, c.col))


def test_walls_separate_every_lit_chamber():
    walls = F.walls(D)
    for c in L.cells():
        here = L.chamber_of(c.row, c.col)
        x0, y0, x1, y1 = D.cell_rect(c.row, c.col)
        if c.col < 12:
            right = L.chamber_of(c.row, c.col + 1)
            if right.id != here.id and (here.key or right.key):
                assert walls.contains(LineString([(x1, y0 + 1), (x1, y1 - 1)]))
        if c.row < 11 and (c.key or L.chamber_of(c.row + 1, c.col).key):
            assert walls.contains(LineString([(x0 + 1, y1), (x1 - 1, y1)]))


def test_walls_never_touch_letters():
    assert F.walls(D).intersection(F.letters(D)).area == 0


def test_one_notch_per_vertical_segment_sized_from_strip():
    d = Dims(strip_w=10.0)
    n = F.notches(d)
    assert len(n.geoms) == sum(1 for s in F.wall_segments(d) if s.vertical)
    assert all(abs((g.bounds[3] - g.bounds[1]) - 11.0) < 1e-6 for g in n.geoms)


def test_wall_corners_are_closed_and_dots_present():
    walls = F.walls(D)
    x, y = D.grid_x0, D.grid_y0          # grid top-left corner junction
    assert walls.contains(box(x - 0.6, y - 0.6, x + 0.6, y + 0.6))
    assert len(F.dots(D).geoms) == 4
    assert walls.intersection(F.dots(D)).area == 0


def test_overlapping_font_contours_are_solid_and_counters_are_holes():
    a = _glyph(0, 12)                       # "A": overlaps must not leave stray holes
    assert sum(len(p.interiors) for p in getattr(a, "geoms", [a])) == 1
    o = _glyph(4, 0)                        # "O": counter must be empty
    ox0, oy0, ox1, oy1 = o.bounds
    assert o.intersection(box((ox0 + ox1) / 2 - 1, (oy0 + oy1) / 2 - 1, (ox0 + ox1) / 2 + 1, (oy0 + oy1) / 2 + 1)).area == 0


def test_q_tail_inside_bowl_is_kept_and_counter_is_open():
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    from shapely.geometry import Polygon
    from clock.glyphs import _raw
    rings = sorted((Polygon(p).buffer(0) for p in
                    TextPath((0, 0), "Q", size=100, prop=FontProperties(fname=D.font)).to_polygons()),
                   key=lambda p: p.area)
    tail, counter, outer = rings                      # tail (smallest), counter, outer bowl
    q = _raw("Q", D.font)
    assert q.area >= outer.area - counter.area
    inside_tail = tail.intersection(counter)          # the part of the tail inside the bowl
    assert inside_tail.area > 1 and q.contains(inside_tail.buffer(-0.3))
    free = counter.difference(tail).buffer(-3)        # open counter away from the tail
    assert not free.is_empty and q.intersection(free).area == 0
