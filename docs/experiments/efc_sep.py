import sys, subprocess
sys.path.insert(0, r"C:\Users\Daniel\AppData\Local\Temp\claude\s\078181376157\scratchpad")
import efc_check as E
from clock.case3d import _solid, _to_trimesh
from clock.dims import DEFAULT as D
blk, wht = E.sample_geoms()
_to_trimesh(_solid(blk, 0, D.face_t)).export(str(E.OUT / "s_black.stl"))
_to_trimesh(_solid(wht, 0, D.face_t)).export(str(E.OUT / "s_white.stl"))
for efc in (0.2, 0.0):
    g = E.OUT / f"sep{efc}.gcode"
    cmd = [E.PS, "--export-gcode", "--output", str(g), "--dont-arrange",
           "--nozzle-diameter", "0.4,0.4", "--filament-diameter", "1.75,1.75",
           "--temperature", "215,215", "--first-layer-temperature", "215,215",
           "--layer-height", "0.2", "--first-layer-height", "0.2", "--perimeters", "2",
           "--elefant-foot-compensation", str(efc), "--use-relative-e-distances",
           "--bed-shape", "0x0,360x0,360x360,0x360", str(E.OUT / "s_black.stl"), str(E.OUT / "s_white.stl")]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(r.returncode, r.stderr[-300:].strip())
    for z in (0.2, 0.6):
        p = E.layer_paths(g, z)
        from shapely.ops import unary_union
        both = unary_union([p[0], p[1]])
        gap = both.buffer(0.6).buffer(-0.6).difference(both).intersection(p[1].buffer(1.0))
        print(f"separate objects, EFC {efc} z={z}: white {p[1].area:6.1f} (tool1 area {p[0].area:7.1f})  gap near letters {gap.area:6.2f} mm^2")
