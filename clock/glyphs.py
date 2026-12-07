"""Font text -> shapely polygons (local coordinates, origin baseline-left, y down)."""
from functools import lru_cache

from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely.affinity import scale
from shapely.geometry import LinearRing, MultiPolygon, Polygon
from shapely.ops import unary_union


def _combine(rings: list[list[tuple[float, float]]]) -> MultiPolygon:
    """Fill by winding direction: rings wound like the largest ring are solid, the rest are counters.

    Plain even-odd would punch holes where the font's overlapping contours (e.g. the
    crossbar of an A over its stems) intersect, so overlaps are unioned instead.
    """
    polys = [(Polygon(r).buffer(0), LinearRing(r).is_ccw) for r in rings if len(r) >= 3]
    polys = [(p, ccw) for p, ccw in polys if not p.is_empty]
    if not polys:
        return MultiPolygon()
    solid_ccw = max(polys, key=lambda t: t[0].area)[1]
    solid = unary_union([p for p, ccw in polys if ccw == solid_ccw])
    holes = [p for p, ccw in polys if ccw != solid_ccw]
    acc = solid.difference(unary_union(holes)) if holes else solid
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
