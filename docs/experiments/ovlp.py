import sys, subprocess, re
from pathlib import Path
sys.path.insert(0, r"C:\Users\Daniel\AppData\Local\Temp\claude\s\078181376157\scratchpad")
import efc_check as E
from shapely.geometry import LineString
from shapely.ops import unary_union
src = Path(r"C:\Users\Daniel\projects\word clock schwabisch\out\samples\sample4_exact+0.4mm_white_backing.3mf")
blk, wht = E.sample_geoms()
def run(overlap, em):
    g = E.OUT / f"ov{overlap}_{em}.gcode"
    cmd = [E.PS, "--export-gcode", "--output", str(g), "--nozzle-diameter", "0.4,0.4", "--filament-diameter", "1.75,1.75",
           "--temperature", "240,240", "--first-layer-temperature", "240,240", "--layer-height", "0.2", "--first-layer-height", "0.2",
           "--perimeters", "2", "--perimeter-generator", "arachne", "--top-solid-layers", "5", "--bottom-solid-layers", "4",
           "--top-fill-pattern", "monotoniclines", "--infill-overlap", overlap, "--use-relative-e-distances",
           "--bed-shape", "0x0,360x0,360x360,0x360", str(src)]
    subprocess.run(cmd, capture_output=True, check=True)
    # rebuild layer at z=0.6 with widths scaled by the extrusion multiplier
    tool, z, w, x, y, segs = 0, None, 0.45, 0, 0, []
    for line in g.read_text().splitlines():
        if line.startswith(";Z:"): z = float(line[3:])
        elif line.startswith(";WIDTH:"): w = float(line[7:])
        elif re.match(r"^T\d", line): tool = int(line[1])
        elif line.startswith(("G1", "G0")):
            mx = re.search(r"X([-\d.]+)", line); my = re.search(r"Y([-\d.]+)", line); me = re.search(r"E([-\d.]+)", line)
            nx = float(mx.group(1)) if mx else x; ny = float(my.group(1)) if my else y
            if tool == 0 and me and float(me.group(1)) > 0 and z is not None and abs(z - 0.6) < 1e-6 and (nx, ny) != (x, y):
                segs.append(LineString([(x, y), (nx, ny)]).buffer(w * em / 2, cap_style="round"))
            x, y = nx, ny
    printed = unary_union(segs)
    # black part outline on the bed: PrusaSlicer centres the object; align by bounds
    bx0, by0, bx1, by1 = printed.bounds; ox0, oy0, ox1, oy1 = blk.bounds
    from shapely.affinity import translate, scale
    target = translate(scale(blk, 1, -1, origin=(0, 0)), 0, 0)   # file is y-down? keep, then align bounds
    tb = target.bounds; target = translate(target, bx0 - tb[0], by0 - tb[1])
    holes = target.buffer(-0.05).difference(printed)
    pin = [g for g in getattr(holes, "geoms", [holes]) if g.area > 0.0005]
    print(f"infill overlap {overlap:>4}, extrusion multiplier {em}: uncovered spots in black layer {len(pin):4d}, total {holes.area:6.2f} mm^2")
for ov, em in (("15%", 0.9), ("15%", 1.0), ("40%", 1.0), ("40%", 0.9)):
    run(ov, em)
