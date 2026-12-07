"""Font text -> shapely polygons (local coordinates, origin baseline-left, y down)."""
from functools import lru_cache

from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely.affinity import scale
from shapely.geometry import LinearRing, LineString, MultiPolygon, Point, Polygon
from shapely.ops import polygonize, unary_union


def _winding(rings: list[list[tuple[float, float]]], x: float, y: float) -> int:
    """Signed winding number of all rings around (x, y): +1 per counter-clockwise ring containing it."""
    w = 0
    for r in rings:
        ring = LinearRing(r)
        if Polygon(ring).buffer(0).contains(Point(x, y)):
            w += 1 if ring.is_ccw else -1
    return w


def _combine(rings: list[list[tuple[float, float]]]) -> MultiPolygon:
    """True nonzero-winding fill of the font's contours.

    The ring segments are noded into an arrangement of faces; a face is solid when the
    signed winding of all rings around its representative point is not zero. This keeps
    overlapping same-wound contours solid (the crossbar of an A) and keeps a tail drawn
    across a counter (the Q) while the counter itself stays open.
    """
    rings = [r for r in rings if len(r) >= 3 and not Polygon(r).buffer(0).is_empty]
    if not rings:
        return MultiPolygon()
    lines = unary_union([LineString(list(r) + [r[0]]) for r in rings])
    faces = [f for f in polygonize(lines)
             if _winding(rings, *f.representative_point().coords[0]) != 0]
    acc = unary_union(faces)
    if acc.is_empty:
        return MultiPolygon()
    return acc if isinstance(acc, MultiPolygon) else MultiPolygon([acc])


def _raw(text: str, font_path: str) -> MultiPolygon:
    """Glyphs at an arbitrary size, y up, as font units scaled by TextPath."""
    path = TextPath((0, 0), text, size=100, prop=FontProperties(fname=font_path))
    return _combine([list(map(tuple, p)) for p in path.to_polygons()])


@lru_cache(maxsize=None)
def glyph_polygons(text: str, cap_height: float, font_path: str) -> MultiPolygon:
    h = _raw("H", font_path).bounds
    k = cap_height / (h[3] - h[1])
    geom = scale(_raw(text, font_path), k, -k, origin=(0, 0))  # flip to y down
    return geom if isinstance(geom, MultiPolygon) else MultiPolygon([geom])
