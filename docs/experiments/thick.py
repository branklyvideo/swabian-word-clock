import sys, subprocess
from pathlib import Path
sys.path.insert(0, r"C:\Users\Daniel\AppData\Local\Temp\claude\s\078181376157\scratchpad")
import efc_check as E, samples3 as S3
from shapely.geometry import Point, box
from shapely.ops import unary_union
from clock.case3d import _solid, _to_trimesh
from clock.export3mf import write_3mf
out = Path(r"C:\Users\Daniel\projects\word clock schwabisch\out\samples")
plate = box(0, 0, 60, 35)
blk, wht = E.sample_geoms()
for n, face in ((8, 2.0), (9, 2.2)):
    marks = unary_union([Point(3.5 + 3.2 * i, 31.5).buffer(1.0) for i in range(n)])
    letters = unary_union([wht, marks])
    black = _solid(plate.difference(letters), 0, face)
    clear = _solid(letters, 0, face) + _solid(plate, face, face + 0.4)
    name = f"sample{n}_face{face:.1f}mm+0.4mm_clear_backing"
    write_3mf(out / f"{name}.3mf", name, [("black", _to_trimesh(black), 1), ("white", _to_trimesh(clear), 2)])
    S3.leaks.__globals__  # reuse slicing settings from samples3.leaks
    g = E.OUT / f"{name}.gcode"
    cmd = [E.PS, "--export-gcode", "--output", str(g), "--nozzle-diameter", "0.4,0.4", "--filament-diameter", "1.75,1.75",
           "--temperature", "240,240", "--first-layer-temperature", "240,240", "--layer-height", "0.2", "--first-layer-height", "0.2",
           "--perimeters", "2", "--perimeter-generator", "arachne", "--top-solid-layers", "5", "--bottom-solid-layers", "4",
           "--top-fill-pattern", "monotoniclines", "--infill-overlap", "15%", "--use-relative-e-distances",
           "--bed-shape", "0x0,360x0,360x360,0x360", str(out / f"{name}.3mf")]
    subprocess.run(cmd, capture_output=True, check=True)
    print(name)
