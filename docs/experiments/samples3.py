import sys, subprocess, re
from pathlib import Path
sys.path.insert(0, r"C:\Users\Daniel\AppData\Local\Temp\claude\s\078181376157\scratchpad")
import efc_check as E
from shapely.geometry import Point, box, LineString
from shapely.ops import unary_union
from clock.case3d import _solid, _to_trimesh
from clock.dims import DEFAULT as D
from clock.export3mf import write_3mf
out = Path(r"C:\Users\Daniel\projects\word clock schwabisch\out\samples")
blk, wht = E.sample_geoms()
plate = box(0, 0, 60, 35)
BACK = 0.4

def make(n, inset):
    marks = unary_union([Point(3.5 + 3.2 * i, 31.5).buffer(1.0) for i in range(n)])
    letters = unary_union([wht, marks])
    if inset is None:                       # sample 4 style: clear backing over the whole plate
        black = _solid(plate.difference(letters), 0, D.face_t)
        clear = _solid(letters, 0, D.face_t) + _solid(plate, D.face_t, D.face_t + BACK)
        name = f"sample{n}_exact+0.4mm_clear_backing"
    else:                                   # the new idea: black backing with smaller clear windows
        window = letters.buffer(-inset, join_style="mitre")
        black = _solid(plate.difference(letters), 0, D.face_t) + _solid(plate.difference(window), D.face_t, D.face_t + BACK)
        clear = _solid(letters, 0, D.face_t) + _solid(window, D.face_t, D.face_t + BACK)
        name = f"sample{n}_black_backing_window-{inset:.1f}mm"
    path = out / f"{name}.3mf"
    write_3mf(path, name, [("black", _to_trimesh(black), 1), ("white", _to_trimesh(clear), 2)])
    return path, letters

def leaks(path, letters):
    g = E.OUT / (path.stem + ".gcode")
    cmd = [E.PS, "--export-gcode", "--output", str(g), "--nozzle-diameter", "0.4,0.4", "--filament-diameter", "1.75,1.75",
           "--temperature", "240,240", "--first-layer-temperature", "240,240", "--layer-height", "0.2", "--first-layer-height", "0.2",
           "--perimeters", "2", "--perimeter-generator", "arachne", "--top-solid-layers", "5", "--bottom-solid-layers", "4",
           "--top-fill-pattern", "monotoniclines", "--infill-overlap", "15%", "--use-relative-e-distances",
           "--bed-shape", "0x0,360x0,360x360,0x360", str(path)]
    subprocess.run(cmd, capture_output=True, check=True)
    layers, tool, z, w, x, y = {}, 0, None, 0.45, 0, 0
    for line in g.read_text().splitlines():
        if line.startswith(";Z:"): z = round(float(line[3:]), 2)
        elif line.startswith(";WIDTH:"): w = float(line[7:])
        elif re.match(r"^T\d", line): tool = int(line[1])
        elif line.startswith(("G1", "G0")):
            mx = re.search(r"X([-\d.]+)", line); my = re.search(r"Y([-\d.]+)", line); me = re.search(r"E([-\d.]+)", line)
            nx = float(mx.group(1)) if mx else x; ny = float(my.group(1)) if my else y
            if tool == 0 and me and float(me.group(1)) > 0 and z is not None and (nx, ny) != (x, y):
                layers.setdefault(z, []).append(LineString([(x, y), (nx, ny)]).buffer(w * 0.9 / 2, cap_style="round"))  # multiplier 0.9
            x, y = nx, ny
    black_layers = [unary_union(v) for k, v in sorted(layers.items())]
    # where light passes: not covered by black in ANY layer; ignore the letters themselves
    part = unary_union(black_layers).buffer(0.3).buffer(-0.3)
    see = part
    for bl in black_layers: see = see.difference(bl)
    bx0, by0 = part.bounds[0], part.bounds[1]; lb = letters.bounds
    from shapely.affinity import translate, scale
    lt = scale(letters, 1, -1, origin=(0, 0)); tb = lt.bounds
    lt = translate(lt, bx0 - 0 - tb[0] + (lb[0] - 0), 0)  # x align by plate origin
    lt = translate(lt, 0, (part.bounds[3] - (35 - lb[1])) - lt.bounds[3] + 0)  # y align (file is y-down)
    leak = see.difference(lt.buffer(0.05))
    spots = [p for p in getattr(leak, "geoms", [leak]) if p.area > 0.0005]
    return len(spots), leak.area

if __name__ == "__main__":
  for n, inset in ((4, None), (6, 0.3), (7, 0.5)):
    p, letters = make(n, inset)
    k, a = leaks(p, letters)
    print(f"{p.name:45s} see-through spots outside letters: {k:3d}  ({a:5.2f} mm^2)")
