import sys, re
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.path as mpath, matplotlib.patches as mpatches
from shapely.geometry import LineString, box
from shapely.ops import unary_union
FACE = {"sample8_face2.0mm+0.4mm_clear_backing": 2.0, "sample9_face2.2mm+0.4mm_clear_backing": 2.2}
D = Path(r"C:\Users\Daniel\AppData\Local\Temp\claude\s\078181376157\scratchpad\efc")
def parse(g):
    layers, tool, z, w, x, y = {}, 0, None, 0.45, 0, 0
    for line in Path(g).read_text().splitlines():
        if line.startswith(";Z:"): z = round(float(line[3:]), 2)
        elif line.startswith(";WIDTH:"): w = float(line[7:])
        elif re.match(r"^T\d", line): tool = int(line[1])
        elif line.startswith(("G1", "G0")):
            mx = re.search(r"X([-\d.]+)", line); my = re.search(r"Y([-\d.]+)", line); me = re.search(r"E([-\d.]+)", line)
            nx = float(mx.group(1)) if mx else x; ny = float(my.group(1)) if my else y
            if me and float(me.group(1)) > 0 and z is not None and (nx, ny) != (x, y):
                layers.setdefault((z, tool), []).append(LineString([(x, y), (nx, ny)]).buffer(w * 0.9 / 2, cap_style="round"))
            x, y = nx, ny
    return {k: unary_union(v) for k, v in layers.items()}
names = ["sample4_exact+0.4mm_clear_backing", "sample8_face2.0mm+0.4mm_clear_backing", "sample9_face2.2mm+0.4mm_clear_backing", "sample6_black_backing_window-0.3mm"]
fig, axs = plt.subplots(1, 4, figsize=(24, 5.6))
for ax, n in zip(axs, names):
    L = parse(D / f"{n}.gcode")
    zs = sorted({z for z, t in L})
    black = [L.get((z, 0), box(0, 0, 0, 0)) for z in zs]
    face_clear = unary_union([L[(z, 1)] for z in zs if z <= FACE.get(n, 1.2) + 1e-6 and (z, 1) in L])   # the letters as printed
    part = unary_union(black + [face_clear]).buffer(0.4).buffer(-0.4)
    see = part
    for b in black: see = see.difference(b)
    leak = see.difference(face_clear)                 # light passing where there is no letter
    spots = [p for p in getattr(leak, "geoms", [leak]) if p.area > 0.001]
    ax.set_facecolor("white")
    def draw(geom, col):
        for p in getattr(geom, "geoms", [geom]):
            if p.is_empty or not hasattr(p, "exterior"): continue
            path = mpath.Path.make_compound_path(*[mpath.Path(list(r.coords)) for r in [p.exterior, *p.interiors]])
            ax.add_patch(mpatches.PathPatch(path, color=col, lw=0))
    draw(part.difference(face_clear), "black"); draw(face_clear, "#9ad")
    for p in spots:
        c = p.centroid; ax.plot(c.x, c.y, "o", ms=5, mfc="none", mec="#ff3b00", mew=1.6)
    x0, y0, x1, y1 = part.bounds
    ax.set_xlim(x0 - 1, x1 + 1); ax.set_ylim(y0 - 1, y1 + 1); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"{n}\nsee-through spots: {len(spots)}", fontsize=10)
    print(n, len(spots), round(leak.area, 3))
plt.tight_layout(); plt.savefig(r"C:\Users\Daniel\AppData\Local\Temp\claude\s\078181376157\scratchpad\backing_compare.png", dpi=80)
