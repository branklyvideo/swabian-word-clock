"""Table foot: an L that screws onto the back cover so the clock stands leaning back 15 degrees.

Standing, the clock rests on its rear bottom edge (the cover's bottom edge) and on the foot's
sole; its centre of mass then sits behind that edge, so a bump first rocks it back to upright
before it could tip forward. Print orientation: the L profile lies on the bed (X back along
the table from the corner, Y up from the table), the width runs up in Z with Z = face x - FOOT_X0.
"""
import math

import manifold3d as m3
import trimesh
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from .case3d import _solid, _to_trimesh
from .cover3d import FOOT_INSERTS
from .dims import DEFAULT, Dims

FOOT_LEAN = 15.0          # degrees the clock leans back
FOOT_W, FOOT_T = 40.0, 5.0
TONGUE_L, SOLE_L = 40.0, 70.0
FOOT_X0 = 155.0           # face x of the foot's side edge: the foot spans x 155..195
FILLET = 9.0              # inner-corner fillet legs: full width, prints from the bed, clear of the screw heads
SCREW_HOLE_D = 3.4        # M3 x 12 clearance; the screws cut into the cover's bosses


def foot_body(d: Dims = DEFAULT) -> trimesh.Trimesh:
    a = math.radians(FOOT_LEAN)
    u = (math.sin(a), math.cos(a))
    n = (math.cos(a), -math.sin(a))

    def p(s, t):
        return (s * u[0] + t * n[0], s * u[1] + t * n[1])

    tongue = Polygon([p(0, 0), p(TONGUE_L, 0), p(TONGUE_L, FOOT_T), p(0, FOOT_T)])
    sole = box(0, 0, SOLE_L, FOOT_T)
    # fillet in the inner corner, where the tongue's back face meets the sole's top
    cs = (FOOT_T + FOOT_T * math.sin(a)) / math.cos(a)              # that corner, as distance up the tongue
    c = p(cs, FOOT_T)
    fillet = Polygon([c, p(cs + FILLET, FOOT_T), (c[0] + FILLET, c[1])])
    # nothing may cross the cover's line (n . (X, Y) >= 0) or drop below the table (Y >= 0)
    keep = Polygon([p(0, 0), p(200, 0), p(200, 200), p(0, 200)]).intersection(box(-1, 0, 300, 300))
    profile = unary_union([tongue, sole, fillet]).intersection(keep)
    body = _solid(profile, 0.0, FOOT_W)

    along = d.outer - FOOT_INSERTS[0][1]                 # the cover's bosses: 20 mm up from its bottom edge
    sx, sy = p(along, -1.5)
    for x, _ in FOOT_INSERTS:
        hole = m3.Manifold.cylinder(FOOT_T + 3.0, SCREW_HOLE_D / 2, SCREW_HOLE_D / 2, 32) \
            .rotate([0.0, 90.0, 0.0]).rotate([0.0, 0.0, -FOOT_LEAN]).translate([sx, sy, x - FOOT_X0])
        body = body - hole
    return _to_trimesh(body)
