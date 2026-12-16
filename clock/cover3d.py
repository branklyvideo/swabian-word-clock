"""Printed back cover: closes the electronics bay so the clock can also stand on a table.

It sits on the rear edge of the case walls, held by six separate printed spacers that span
the bay (spacers_body): each is screwed onto the back of the LED plate from its LED side, and
the cover onto them from outside, with short countersunk M3 x 8 at both ends. Inside: a
ledge for the second USB-C breakout (its socket at an opening in the cover), two bosses for
the table foot's screws, and four posts for the perfboard. Built in clock coordinates
(x right, y down, z back from the face) and returned in print orientation: outer face on the
bed, i.e. turned over its x axis (x stays, y runs the other way), like the LED plate.
"""
import manifold3d as m3
import trimesh
from shapely.geometry import MultiPolygon, Point, box
from shapely.ops import unary_union

from .backplate import KEYHOLES, keyhole_shape
from .case3d import USB_C, _hole_cutter, _solid, _to_trimesh_exact
from .dims import DEFAULT, POSTS, Dims

COVER_POSTS = POSTS + [(62.5, 175.0), (287.5, 175.0)]   # spacers; over case posts, which back the plate
TUBE_HOLE_D = 3.4                                         # M3 clearance
CSK_D = 6.3          # 90 deg countersink: countersunk M3 x 8 (DIN 965) sit flush, here and on the LED plate
BACK_USB = (175.0, 295.0)          # opening centre (face x, y): 55 mm above the bottom edge
LEDGE_X = (163.0, 187.0)           # breakout lies on it, socket edge against the cover
LEDGE_T, LEDGE_D = 3.0, 15.0       # thickness (y), reach into the bay (z)
SOCKET_UP = 3.2                    # socket centre above the board's underside: 1.6 PCB + half socket
LEDGE_HOLES_X = (167.0, 183.0)     # the board's holes: 16 mm apart, 5.0 mm behind the socket front
LEDGE_HOLE_D, LEDGE_HOLE_IN = 3.4, 5.0                     # M3 x 8 + nut
FOOT_INSERTS = [(163.0, 330.0), (187.0, 330.0)]           # foot screws: 20 mm above the bottom edge
BOSS_D, BOSS_H, BOSS_PILOT_DEPTH = 9.0, 6.0, 8.0
PERF_HOLES = [(202.0, 243.0), (268.0, 243.0), (202.0, 287.0), (268.0, 287.0)]  # 70 x 50 board, holes 66 x 44 apart (measured)
PERF_POST_D, PERF_POST_H, PERF_HOLE_D = 6.0, 6.0, 1.8      # M2 self-tapping


def _stadium(cx: float, cy: float, w: float, h: float):
    r = h / 2
    return unary_union([box(cx - w / 2 + r, cy - r, cx + w / 2 - r, cy + r),
                        Point(cx - w / 2 + r, cy).buffer(r, 48), Point(cx + w / 2 - r, cy).buffer(r, 48)])


def _ledge_top() -> float:
    return BACK_USB[1] + SOCKET_UP


def feature_footprints(d: Dims = DEFAULT) -> MultiPolygon:
    """Footprints (face coordinates) of the inside features (not the separate spacers)."""
    top = _ledge_top()
    parts = [box(LEDGE_X[0], top, LEDGE_X[1], top + LEDGE_T)]
    parts += [Point(x, y).buffer(BOSS_D / 2, 64) for x, y in FOOT_INSERTS]
    parts += [Point(x, y).buffer(PERF_POST_D / 2, 64) for x, y in PERF_HOLES]
    u = unary_union(parts)
    return u if isinstance(u, MultiPolygon) else MultiPolygon([u])


def cover_body(d: Dims = DEFAULT) -> trimesh.Trimesh:
    zi, zo = d.case_depth, d.case_depth + d.cover_t          # inner / outer face
    _, w, h = USB_C
    holes = unary_union([keyhole_shape(x, y) for x, y in KEYHOLES]
                        + [_stadium(*BACK_USB, w, h)]
                        + [Point(x, y).buffer(TUBE_HOLE_D / 2, 32) for x, y in COVER_POSTS])
    body = _solid(box(0, 0, d.outer, d.outer).difference(holes), zi, zo)

    top = _ledge_top()
    body = body + _solid(box(LEDGE_X[0], top, LEDGE_X[1], top + LEDGE_T), zi - LEDGE_D, zi)
    body = body + _solid(unary_union([Point(x, y).buffer(BOSS_D / 2, 64) for x, y in FOOT_INSERTS]),
                         zi - BOSS_H, zi)
    body = body + _solid(unary_union([Point(x, y).buffer(PERF_POST_D / 2, 48) for x, y in PERF_HOLES]),
                         zi - PERF_POST_H, zi)

    # holes after all solids: the M2 pair across the ledge, the blind pilots
    for x, y in COVER_POSTS:    # 45 deg cone, CSK_D wide at the outer face (it prints fine face-down)
        r0 = CSK_D / 2 - 1.6
        body = body - m3.Manifold.cylinder(2.1, r0, r0 + 2.1, 48).translate([x, y, zo - 1.6])
    for hx in LEDGE_HOLES_X:
        body = body - _hole_cutter(Point(hx, zi - LEDGE_HOLE_IN).buffer(LEDGE_HOLE_D / 2, 24),
                                   top + LEDGE_T + 1.0, LEDGE_T + 3.0)
    body = body - _solid(unary_union([Point(x, y).buffer(d.pilot_d / 2, 32) for x, y in FOOT_INSERTS]),
                         zo - BOSS_PILOT_DEPTH, zo + 1.0)
    body = body - _solid(unary_union([Point(x, y).buffer(PERF_HOLE_D / 2, 24) for x, y in PERF_HOLES]),
                         zi - PERF_POST_H - 0.5, zi)

    mesh = _to_trimesh_exact(body)      # countersinks: see _to_trimesh_exact
    mesh.apply_transform([[1, 0, 0, 0],
                          [0, -1, 0, d.outer],
                          [0, 0, -1, zo],
                          [0, 0, 0, 1]])
    return mesh


def spacers_body(d: Dims = DEFAULT) -> trimesh.Trimesh:
    """The six spacers between LED plate and cover, standing on the bed in a row.

    Each is a solid cylinder as long as the bay, with a pilot hole for a self-tapping M3 x 8 at
    both ends: one screwed in from the LED side of the plate, one from outside the cover.
    """
    parts = []
    for i in range(len(COVER_POSTS)):
        x = i * (d.post_d + 6.0)
        s = m3.Manifold.cylinder(d.bay, d.post_d / 2, d.post_d / 2, 64).translate([x, 0.0, 0.0])
        for z0 in (-1.0, d.bay - d.pilot_depth):
            s = s - m3.Manifold.cylinder(d.pilot_depth + 1.0, d.pilot_d / 2, d.pilot_d / 2, 32)                 .translate([x, 0.0, z0])
        parts.append(s)
    return _to_trimesh_exact(m3.Manifold.batch_boolean(parts, m3.OpType.Add))
