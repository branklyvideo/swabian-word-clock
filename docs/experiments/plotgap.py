import sys, re
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import LineString
from shapely.ops import unary_union
def layer(g, em):
    tool, z, w, x, y, segs = 0, None, 0.45, 0, 0, {0: [], 1: []}
    for line in Path(g).read_text().splitlines():
        if line.startswith(";Z:"): z = float(line[3:])
        elif line.startswith(";WIDTH:"): w = float(line[7:])
        elif re.match(r"^T\d", line): tool = int(line[1])
        elif line.startswith(("G1", "G0")):
            mx = re.search(r"X([-\d.]+)", line); my = re.search(r"Y([-\d.]+)", line); me = re.search(r"E([-\d.]+)", line)
            nx = float(mx.group(1)) if mx else x; ny = float(my.group(1)) if my else y
            if me and float(me.group(1)) > 0 and z is not None and abs(z - 0.6) < 1e-6 and (nx, ny) != (x, y):
                segs[tool].append(LineString([(x, y), (nx, ny)]).buffer(w * em / 2, cap_style="round"))
            x, y = nx, ny
    return unary_union(segs[0]), unary_union(segs[1])
fig, axs = plt.subplots(1, 2, figsize=(14, 7))
for ax, (name, em, title) in zip(axs, (("efc/ov15%_0.9.gcode", 0.9, "your settings: overlap 15%, multiplier 0.9"),
                                       ("efc/ov40%_1.0.gcode", 1.0, "overlap 40%, multiplier 1.0"))):
    b, w = layer(name, em)
    from shapely.geometry import box
    x0, y0, x1, y1 = w.bounds
    view = box(x0 - 4, y0 - 3, x0 + 16, y1 + 3)
    part = unary_union([b, w]).buffer(0.3).buffer(-0.3)          # the printed part's outline (gaps closed)
    lit = part.intersection(view).difference(unary_union([b, w]))  # inside the part but not covered = light leaks
    ax.set_facecolor("white")
    def draw(geom, col):
        from shapely.geometry import Polygon
        for p in getattr(geom, "geoms", [geom]):
            if p.is_empty or not hasattr(p, "exterior"): continue
            path = matplotlib.path.Path.make_compound_path(*[matplotlib.path.Path(list(r.coords)) for r in [p.exterior, *p.interiors]])
            ax.add_patch(matplotlib.patches.PathPatch(path, color=col, lw=0))
    import matplotlib.path, matplotlib.patches
    draw(b.intersection(view), "black"); draw(w.intersection(view), "#9ad"); draw(lit, "#ff3b00")
    ax.set_xlim(x0 - 4, x0 + 16); ax.set_ylim(y0 - 3, y1 + 3); ax.set_aspect("equal"); ax.set_title(title + "  (red = light gets through)"); ax.set_xticks([]); ax.set_yticks([])
plt.tight_layout(); plt.savefig("gap_compare.png", dpi=90)
