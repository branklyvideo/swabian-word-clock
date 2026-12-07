"""PNG previews of the face and the chamber internals (4 px/mm, front view, not mirrored)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import PathPatch  # noqa: E402
from matplotlib.path import Path  # noqa: E402
from shapely.geometry import MultiPolygon, Polygon  # noqa: E402
from shapely.geometry.polygon import orient  # noqa: E402

from . import face2d as F, layout as L  # noqa: E402
from .dims import DEFAULT, Dims, dot_centers  # noqa: E402
from .leds import build_leds  # noqa: E402

PX_PER_MM = 4
UNLIT = (1, 1, 1, 0.15)
LIT = "#fff4dc"
MSG = "#ffd0dc"


def _patch(geom, **kw) -> PathPatch:
    polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    verts, codes = [], []
    for p in polys:
        p = orient(p, 1.0)
        for ring in [p.exterior, *p.interiors]:
            pts = list(ring.coords)
            verts += pts
            codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 2) + [Path.CLOSEPOLY]
    return PathPatch(Path(verts, codes), linewidth=0, **kw)


def _canvas(d: Dims, bg: str):
    fig = plt.figure(figsize=(d.outer / 100, d.outer / 100), dpi=PX_PER_MM * 100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, d.outer)
    ax.set_ylim(d.outer, 0)  # y down, x right: front view
    ax.set_axis_off()
    fig.patch.set_facecolor(bg)
    return fig, ax


def render_front(path, lit_keys=frozenset(), msg=False, d: Dims = DEFAULT) -> None:
    fig, ax = _canvas(d, "black")
    lit_keys = set(lit_keys)
    groups = {UNLIT: [], LIT: [], MSG: []}
    for c in L.cells():
        if c.key == "MSG":
            color = MSG if msg else UNLIT
        else:
            color = LIT if c.key and c.key in lit_keys else UNLIT
        groups[color].append(F.letter(c, d))
    for color, geoms in groups.items():
        for g in geoms:
            ax.add_patch(_patch(g, facecolor=color))
    for name, geom in zip(dot_centers(d), F.dots(d).geoms):
        ax.add_patch(_patch(geom, facecolor=LIT if name in lit_keys else UNLIT))
    fig.savefig(path, dpi=PX_PER_MM * 100, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_internals(path, d: Dims = DEFAULT) -> None:
    fig, ax = _canvas(d, "#202020")
    for ch in L.chambers():
        x0, y0, _, _ = d.cell_rect(ch.row, ch.col_start)
        _, _, x1, y1 = d.cell_rect(ch.row, ch.col_end - 1)
        color = "#d0d0d0" if ch.key else "#404040"
        ax.add_patch(_patch(Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), facecolor=color))
    ax.add_patch(_patch(F.walls(d), facecolor="black"))
    ax.add_patch(_patch(F.notches(d), facecolor="#3070ff", alpha=0.6))
    for led in build_leds(d):
        ax.plot(led.x, led.y, "o", ms=3.5, color="#00c000" if led.used else "#e00000", mew=0)
        if led.index % 5 == 0:
            ax.text(led.x + 1.5, led.y - 1.5, str(led.index), fontsize=5, color="#0040c0")
    fig.savefig(path, dpi=PX_PER_MM * 100, facecolor=fig.get_facecolor())
    plt.close(fig)
