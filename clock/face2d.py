"""Front-view 2D face geometry: letters, dots, grid walls, notches (mm, x right, y down)."""
from dataclasses import dataclass
from functools import lru_cache

from shapely.affinity import translate
from shapely.geometry import LineString, MultiPolygon, Point, box
from shapely.ops import unary_union

from . import layout as L
from .dims import DEFAULT, Dims, dot_centers
from .glyphs import glyph_polygons


def _multi(geom) -> MultiPolygon:
    if geom.is_empty:
        return MultiPolygon()
    return geom if isinstance(geom, MultiPolygon) else MultiPolygon([geom])


def letter(c: L.Cell, d: Dims = DEFAULT):
    """One cell's glyph, centered horizontally by ink bbox, on the shared baseline."""
    g = glyph_polygons(c.char, d.cap_height, d.font)
    x0, y0, x1, y1 = d.cell_rect(c.row, c.col)
    baseline = y0 + d.pitch_y / 2 + d.cap_height / 2
    gx0, _, gx1, _ = g.bounds
    return translate(g, (x0 + x1) / 2 - (gx0 + gx1) / 2, baseline)


@lru_cache(maxsize=None)
def letters(d: Dims = DEFAULT) -> MultiPolygon:
    return _multi(unary_union([letter(c, d) for c in L.cells()]))


def dots(d: Dims = DEFAULT) -> MultiPolygon:
    return MultiPolygon([Point(p).buffer(d.dot_d / 2, quad_segs=32) for p in dot_centers(d).values()])


@dataclass(frozen=True)
class WallSeg:
    x0: float
    y0: float
    x1: float
    y1: float
    vertical: bool
    row: int | None


def wall_segments(d: Dims = DEFAULT) -> list[WallSeg]:
    segs: list[WallSeg] = []
    for r in range(L.ROWS):
        y0 = d.grid_y0 + r * d.pitch_y
        y1 = y0 + d.pitch_y
        for b in range(L.COLS + 1):  # boundary b sits left of column b
            if b in (0, L.COLS):
                need = True
            else:
                left, right = L.chamber_of(r, b - 1), L.chamber_of(r, b)
                need = left.id != right.id and bool(left.key or right.key)
            if need:
                x = d.grid_x0 + b * d.pitch_x
                segs.append(WallSeg(x, y0, x, y1, True, r))
    for b in range(L.ROWS + 1):  # boundary b sits above row b
        y = d.grid_y0 + b * d.pitch_y
        for c in range(L.COLS):
            if b in (0, L.ROWS):
                need = True
            else:
                need = bool(L.chamber_of(b - 1, c).key or L.chamber_of(b, c).key)
            if need:
                x0 = d.grid_x0 + c * d.pitch_x
                segs.append(WallSeg(x0, y, x0 + d.pitch_x, y, False, None))
    return segs


def walls(d: Dims = DEFAULT) -> MultiPolygon:
    # Square caps keep the wall on the boundary line and close every L-junction.
    parts = [LineString([(s.x0, s.y0), (s.x1, s.y1)]).buffer(d.grid_wall / 2, cap_style="square")
             for s in wall_segments(d)]
    for cx, cy in dot_centers(d).values():
        h = d.dot_box / 2
        parts.append(box(cx - h, cy - h, cx + h, cy + h).difference(
            box(cx - h + d.grid_wall, cy - h + d.grid_wall, cx + h - d.grid_wall, cy + h - d.grid_wall)))
    return _multi(unary_union(parts))


def notches(d: Dims = DEFAULT) -> MultiPolygon:
    hw, hh = (d.grid_wall + 0.4) / 2, d.notch_w / 2
    return MultiPolygon([box(s.x0 - hw, d.row_center_y(s.row) - hh, s.x0 + hw, d.row_center_y(s.row) + hh)
                         for s in wall_segments(d) if s.vertical])
