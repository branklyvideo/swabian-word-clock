import sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\Daniel\AppData\Local\Temp\claude\s\078181376157\scratchpad")
import efc_check as E
from shapely.geometry import Point, box
from shapely.ops import unary_union
from clock.case3d import _solid, _to_trimesh
from clock.export3mf import write_3mf
out = Path(r"C:\Users\Daniel\projects\word clock schwabisch\out\samples")
plate = box(0, 0, 60, 35)
blk, wht = E.sample_geoms()
for n, face in ((10, 2.4), (11, 2.6)):
    marks = unary_union([Point(3.5 + 3.2 * i, 31.5).buffer(1.0) for i in range(n)])
    letters = unary_union([wht, marks])
    black = _solid(plate.difference(letters), 0, face)
    clear = _solid(letters, 0, face) + _solid(plate, face, face + 0.4)
    name = f"sample{n}_face{face:.1f}mm+0.4mm_clear_backing"
    write_3mf(out / f"{name}.3mf", name, [("black", _to_trimesh(black), 1), ("white", _to_trimesh(clear), 2)])
    print(name)
