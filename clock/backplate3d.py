"""Printable back plate, built from the same plate_layout as the laser SVG.

Holes go through; the strip placement marks (strip outlines, LED ticks,
direction arrows) become grooves ENGRAVE deep in the LED side, so the chamber
walls still sit flat on the plate. The mesh is returned in print orientation:
LED side up, i.e. the plate turned over its x axis (x stays, y runs the other
way), so the grooves print as the top surface.
"""
import manifold3d as m3
import trimesh
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

from .backplate import DOT_HOLE_D, USB_HOLE_D, PlateLayout, plate_layout, tie_slot
from .case3d import _geoms, _solid, _to_trimesh_exact
from .dims import DEFAULT, Dims
from .leds import Region, build_leds

ENGRAVE = 0.4   # groove depth, two 0.2 mm layers
GROOVE = 0.6    # groove width

# Raised rails along both edges of every strip, so the strip drops in and cannot shift sideways
RAIL_H = 0.6          # height above the LED side, three 0.2 mm layers
RAIL_W = 1.2          # width
RAIL_CLEAR = 0.2      # play between the strip edge and each rail
RAIL_WALL_GAP = 0.8   # rails stop this far from every chamber wall, so the walls still sit flat
RAIL_LED_GAP = 1.0    # a gap in both rails beside each LED centre marks where that LED goes
RAIL_END_FREE = 3.0   # no rail at the strip ends: the soldered wires leave sideways there
HOLE_GAP = 0.5        # rails keep this far from holes and posts

# Power runners (full plate only): one 0.5 mm2 wire in a groove along each side channel of the
# LED side, 5 V on the left and GND on the right. Each row is tapped with one short wire through
# the wall notch at either end (5 V left, GND right), which also keeps the voltage along a row
# even. Each groove ends in the bottom wire hole, where the wire from J3 comes up from the bay.
RUNNER_X = (5.75, 344.25)   # groove centres: 1 mm lip to the plate edge, clear of the long rows' strip ends
RUNNER_W, RUNNER_D = 3.0, 1.6
RUNNER_Y0 = 30.0            # starts above row 1, below the corner-dot boxes


def _holes(lay: PlateLayout, d: Dims):
    return unary_union(
        [Point(x, y).buffer(d.plate_hole_d / 2, 64) for x, y in lay.posts]
        + [Point(x, y).buffer(dia / 2, 64) for x, y, dia in lay.wires]
        + [Point(x, y).buffer(DOT_HOLE_D / 2, 64) for x, y in lay.dots]
        + [Point(x, y).buffer(USB_HOLE_D / 2, 32) for x, y in lay.usb_holes]
        + [tie_slot(x, y) for x, y in lay.ties]
        + list(lay.keyholes))


def rails(d: Dims = DEFAULT, region: Region | None = None) -> MultiPolygon:
    """The rails in face coordinates, as seen from the LED side."""
    lay = plate_layout(d, region)
    inner = d.strip_w / 2 + RAIL_CLEAR
    parts = []
    for sx0, sy0, sx1, sy1 in lay.strips:
        yc, x0, x1 = (sy0 + sy1) / 2, sx0 + RAIL_END_FREE, sx1 - RAIL_END_FREE
        parts += [box(x0, yc - inner - RAIL_W, x1, yc - inner), box(x0, yc + inner, x1, yc + inner + RAIL_W)]
    reach = inner + RAIL_W + 1.0
    keep_out = unary_union(
        [_geoms(d, region)[3].buffer(RAIL_WALL_GAP, join_style="mitre"),
         _holes(lay, d).buffer(HOLE_GAP, 64)]
        + [Point(x, y).buffer(d.post_d / 2 + HOLE_GAP, 64) for x, y in lay.posts]
        + [box(l.x - RAIL_LED_GAP / 2, d.row_center_y(l.row) - reach, l.x + RAIL_LED_GAP / 2,
               d.row_center_y(l.row) + reach) for l in build_leds(d, region) if l.row is not None])
    left = unary_union(parts).difference(keep_out)
    return MultiPolygon([p for p in getattr(left, "geoms", [left]) if not p.is_empty])


def backplate_body(d: Dims = DEFAULT, region: Region | None = None) -> trimesh.Trimesh:
    lay = plate_layout(d, region)
    plate = box(lay.x0, lay.y0, lay.x1, lay.y1).difference(_holes(lay, d))
    half = GROOVE / 2
    marks = unary_union(
        [box(*s).exterior.buffer(half, join_style="mitre") for s in lay.strips]
        + [Polygon(a) for a in lay.arrows]
        + [LineString([(x, ya), (x, yb)]).buffer(half, cap_style="flat") for x, ya, yb in lay.ticks]
    ).intersection(plate)
    # built LED side down (z = 0), then turned over the x axis into print orientation; the rails
    # stand out of the LED side and fill any groove under them
    body = _solid(plate, 0.0, d.plate_t) - _solid(marks, -1.0, ENGRAVE) + _solid(rails(d, region), -RAIL_H, ENGRAVE)
    if region is None:
        grooves = [box(x - RUNNER_W / 2, RUNNER_Y0, x + RUNNER_W / 2,
                       max(y for wx, y, _ in lay.wires if abs(wx - x) < 5.0)) for x in RUNNER_X]
        body = body - _solid(unary_union(grooves), -1.0, RUNNER_D)
        # the 6 cover spacers are screwed on from the LED side: 90 deg countersinks so the heads sit
        # flush, because the case posts rest on the plate right there
        from .cover3d import COVER_POSTS, CSK_D
        for x, y in COVER_POSTS:
            r_top = CSK_D / 2 + 0.5
            body = body - m3.Manifold.cylinder(2.1, r_top, r_top - 2.1, 48).translate([x, y, -0.5])
    mesh = _to_trimesh_exact(body)      # countersinks: see _to_trimesh_exact
    mesh.apply_transform([[1, 0, 0, 0],
                          [0, -1, 0, lay.y0 + lay.y1],
                          [0, 0, -1, d.plate_t],
                          [0, 0, 0, 1]])
    return mesh
