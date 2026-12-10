import sys
sys.path.insert(0, r"C:\Users\Daniel\AppData\Local\Temp\claude\s\078181376157\scratchpad")
import efc_check as E
from clock.case3d import _solid, _to_trimesh
from clock.dims import DEFAULT as D
from clock.export3mf import write_3mf
from shapely.ops import unary_union
blk, wht = E.sample_geoms()
for grow in (0.0, 0.1, 0.2):
    w = wht.buffer(grow, join_style="mitre")
    for order in ("black-first", "white-first"):
        parts = [("black", _to_trimesh(_solid(blk, 0, D.face_t)), 1), ("white", _to_trimesh(_solid(w, 0, D.face_t)), 2)]
        if order == "white-first": parts = parts[::-1]
        src = E.OUT / f"ovl{grow}{order}.3mf"; write_3mf(src, "s", parts)
        g = E.OUT / f"ovl{grow}{order}.gcode"; E.slice_(src, 0.2, g)
        p = E.layer_paths(g, 0.6); both = unary_union([p[0], p[1]])
        ov = p[0].intersection(p[1]).area
        print(f"grow {grow} {order:11s}: black {p[0].area:7.1f} white {p[1].area:6.1f}  overlap of printed paths {ov:5.2f} mm^2")
