import sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\Daniel\AppData\Local\Temp\claude\s\078181376157\scratchpad")
import efc_check as E
from shapely.geometry import Point, box
from shapely.ops import unary_union
from clock.case3d import _solid, _to_trimesh
from clock.dims import DEFAULT as D
from clock.export3mf import write_3mf
out = Path(r"C:\Users\Daniel\projects\word clock schwabisch\out\samples")
blk, wht = E.sample_geoms()
for n, back in ((4, 0.4), (5, 0.6)):
    marks = unary_union([Point(3.5 + 3.2 * i, 31.5).buffer(1.0) for i in range(n)])
    black = _solid(blk.difference(marks), 0, D.face_t)
    white = _solid(unary_union([wht, marks]), 0, D.face_t) + _solid(box(0, 0, 60, 35), D.face_t, D.face_t + back)
    name = f"sample{n}_exact+{back:.1f}mm_white_backing"
    write_3mf(out / f"{name}.3mf", name, [("black", _to_trimesh(black), 1), ("white", _to_trimesh(white), 2)])
    print(name)
