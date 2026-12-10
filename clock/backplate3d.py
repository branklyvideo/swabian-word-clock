"""Printable back plate, built from the same plate_layout as the laser SVG.

Holes go through; the strip placement marks (strip outlines, LED ticks,
direction arrows) become grooves ENGRAVE deep in the LED side, so the chamber
walls still sit flat on the plate. The mesh is returned in print orientation:
LED side up, i.e. the plate turned over its x axis (x stays, y runs the other
way), so the grooves print as the top surface.
"""
import trimesh
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from .backplate import DOT_HOLE_D, USB_HOLE_D, plate_layout, tie_slot
from .case3d import _solid, _to_trimesh
from .dims import DEFAULT, Dims
from .leds import Region

ENGRAVE = 0.4   # groove depth, two 0.2 mm layers
GROOVE = 0.6    # groove width


def backplate_body(d: Dims = DEFAULT, region: Region | None = None) -> trimesh.Trimesh:
    lay = plate_layout(d, region)
    holes = unary_union(
        [Point(x, y).buffer(d.plate_hole_d / 2, 64) for x, y in lay.posts]
        + [Point(x, y).buffer(dia / 2, 64) for x, y, dia in lay.wires]
        + [Point(x, y).buffer(DOT_HOLE_D / 2, 64) for x, y in lay.dots]
        + [Point(x, y).buffer(USB_HOLE_D / 2, 32) for x, y in lay.usb_holes]
        + [tie_slot(x, y) for x, y in lay.ties]
        + list(lay.keyholes))
    plate = box(lay.x0, lay.y0, lay.x1, lay.y1).difference(holes)
    half = GROOVE / 2
    marks = unary_union(
        [box(*s).exterior.buffer(half, join_style="mitre") for s in lay.strips]
        + [Polygon(a) for a in lay.arrows]
        + [LineString([(x, ya), (x, yb)]).buffer(half, cap_style="flat") for x, ya, yb in lay.ticks]
    ).intersection(plate)
    # built LED side down (z = 0), then turned over the x axis into print orientation
    body = _solid(plate, 0.0, d.plate_t) - _solid(marks, -1.0, ENGRAVE)
    mesh = _to_trimesh(body)
    mesh.apply_transform([[1, 0, 0, 0],
                          [0, -1, 0, lay.y0 + lay.y1],
                          [0, 0, -1, d.plate_t],
                          [0, 0, 0, 1]])
    return mesh
