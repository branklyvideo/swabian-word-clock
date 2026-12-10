"""Slice a 2-letter sample with PrusaSlicer CLI and measure gaps between black and white
extrusions on layer 1 and layer 3, with elephant-foot compensation 0.2 vs 0."""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"C:\Users\Daniel\projects\word clock schwabisch")
from shapely.geometry import LineString, box
from shapely.ops import unary_union

from clock.case3d import _solid, _to_trimesh
from clock.dims import DEFAULT as D
from clock.export3mf import write_3mf
from clock.glyphs import glyph_polygons

OUT = Path(__file__).parent / "efc"
OUT.mkdir(exist_ok=True)
PS = r"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe"


def sample_geoms():
    letters = []
    for i, ch in enumerate("AS"):
        g = glyph_polygons(ch, D.cap_height, D.font)
        x0, y0, x1, y1 = g.bounds
        cx, cy = 5 + 25 * i + 12.5, 5 + 12.5
        from shapely.affinity import translate
        letters.append(translate(g, cx - (x0 + x1) / 2, cy + D.cap_height / 2))
    white = unary_union(letters)
    plate = box(0, 0, 60, 35)
    return plate.difference(white), white


def build(path):
    blk, wht = sample_geoms()
    write_3mf(path, "sample", [("black", _to_trimesh(_solid(blk, 0, D.face_t)), 1),
                               ("white", _to_trimesh(_solid(wht, 0, D.face_t)), 2)])
    return wht


def slice_(src, efc, gcode):
    cmd = [PS, "--export-gcode", "--output", str(gcode),
           "--nozzle-diameter", "0.4,0.4", "--filament-diameter", "1.75,1.75",
           "--temperature", "215,215", "--first-layer-temperature", "215,215",
           "--layer-height", "0.2", "--first-layer-height", "0.2", "--perimeters", "2",
           "--elefant-foot-compensation", str(efc),
           "--use-relative-e-distances",
           "--bed-shape", "0x0,360x0,360x360,0x360", str(src)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-2000:], r.stderr[-2000:])
        raise SystemExit(1)


def layer_paths(gcode, z_target):
    tool, z, width, x, y = 0, None, 0.45, 0.0, 0.0
    paths = {0: [], 1: []}
    for line in Path(gcode).read_text().splitlines():
        if line.startswith(";Z:"):
            z = float(line[3:])
        elif line.startswith(";WIDTH:"):
            width = float(line[7:])
        elif re.match(r"^T\d", line):
            tool = int(line[1])
        elif line.startswith("G1") or line.startswith("G0"):
            mx = re.search(r"X([-\d.]+)", line); my = re.search(r"Y([-\d.]+)", line)
            me = re.search(r"E([-\d.]+)", line)
            nx = float(mx.group(1)) if mx else x
            ny = float(my.group(1)) if my else y
            if me and float(me.group(1)) > 0 and z is not None and abs(z - z_target) < 1e-6 and (nx, ny) != (x, y):
                paths[tool].append(LineString([(x, y), (nx, ny)]).buffer(width / 2, cap_style="round"))
            x, y = nx, ny
    return {t: unary_union(p) for t, p in paths.items()}


if __name__ == "__main__":
    src = OUT / "sample.3mf"
    build(src)
    for efc in (0.2, 0.0):
        g = OUT / f"efc{efc}.gcode"
        slice_(src, efc, g)
        for z in (0.2, 0.6):
            p = layer_paths(g, z)
            both = unary_union([p[0], p[1]])
            hull = both.envelope
            # gaps: area inside the part outline not covered by either material
            outline = unary_union([both.buffer(0.6).buffer(-0.6)])
            gap = outline.difference(both)
            # restrict to the letter neighbourhood (white tool area grown by 1 mm)
            near = p[1].buffer(1.0)
            g_near = gap.intersection(near)
            print(f"EFC {efc}  z={z}: black {p[0].area:7.1f}  white {p[1].area:6.1f}  "
                  f"gap near letters {g_near.area:6.2f} mm^2")
