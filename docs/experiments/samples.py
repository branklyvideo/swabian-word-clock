import sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\Daniel\AppData\Local\Temp\claude\s\078181376157\scratchpad")
import efc_check as E
from shapely.geometry import Point
from shapely.ops import unary_union
from clock.case3d import _solid, _to_trimesh
from clock.dims import DEFAULT as D
from clock.export3mf import write_3mf
out = Path(r"C:\Users\Daniel\projects\word clock schwabisch\out\samples"); out.mkdir(parents=True, exist_ok=True)
blk, wht = E.sample_geoms()
for n, grow in enumerate((0.0, 0.1, 0.2), start=1):
    marks = unary_union([Point(3.5 + 3.2 * i, 31.5).buffer(1.0) for i in range(n)])   # n white dots = variant n
    black = blk.difference(marks)
    white = unary_union([wht.buffer(grow, join_style="mitre"), marks])   # grown letters overlap the black; PrusaSlicer gives the overlap to the later (white) part
    name = f"sample{n}_letters+{grow:.1f}mm"
    write_3mf(out / f"{name}.3mf", name, [("black", _to_trimesh(_solid(black, 0, D.face_t)), 1),
                                          ("white", _to_trimesh(_solid(white, 0, D.face_t)), 2)])
    print(out / f"{name}.3mf")
