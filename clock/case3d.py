"""3D black and white bodies (full case and test piece), print coordinates X=x, Y=y, Z=z (no mirror)."""
import math

import manifold3d as m3
import numpy as np
import trimesh
from shapely.geometry import MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

from . import face2d as F
from . import layout as L
from .dims import DEFAULT, Dims, all_posts, dot_centers
from .leds import Region

SENSOR_HOLE = (260.0, 6.0)   # (x, diameter), in the TOP wall: standing on a table must not cover it
USB_C = (175.0, 13.0, 7.0)   # (x, width, height) in the bottom wall, centred: fits a USB-C plug's overmold


def _polys(geom):
    if geom.is_empty:
        return []
    return list(geom.geoms) if hasattr(geom, "geoms") else [geom]


def _solid(geom, z0: float, z1: float) -> m3.Manifold:
    """Extrude a shapely geometry (holes allowed) from z0 to z1."""
    parts = []
    for p in _polys(geom):
        if p.is_empty or p.area <= 0:
            continue
        rings = [np.asarray(p.exterior.coords)[:-1]] + [np.asarray(r.coords)[:-1] for r in p.interiors]
        cs = m3.CrossSection(rings, m3.FillRule.EvenOdd)
        parts.append(cs.extrude(z1 - z0).translate([0.0, 0.0, z0]))
    return m3.Manifold.batch_boolean(parts, m3.OpType.Add) if parts else m3.Manifold()


def _to_trimesh(m: m3.Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties[:, :3], dtype=np.float64),
                        faces=np.asarray(mesh.tri_verts), process=True)
    return t


def _to_trimesh_exact(m: m3.Manifold) -> trimesh.Trimesh:
    """Like _to_trimesh, but keeps manifold's mesh as it is. trimesh's vertex welding can merge
    near-coincident vertices (e.g. where a countersink cone meets a hole) and tear a closed
    body open; the manifold output is already closed and indexed."""
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties[:, :3], dtype=np.float64),
                           faces=np.asarray(mesh.tri_verts), process=False)


def _teardrop(x: float, zc: float, diameter: float, z_max: float) -> Polygon:
    """XZ-plane profile (2D y = Z): circle plus a 90 degree point toward +Z, flattened at z_max."""
    r = diameter / 2
    k = r / math.sqrt(2)
    tip = Polygon([(x, zc + r * math.sqrt(2)), (x + k, zc + k), (x - k, zc + k)])
    drop = unary_union([Point(x, zc).buffer(r, quad_segs=32), tip])
    return drop.intersection(box(x - r - 1, zc - r - 1, x + r + 1, z_max))


def _hole_cutter(profile: Polygon, y_hi: float, depth: float) -> m3.Manifold:
    """Extrude an XZ profile along y so it spans y_hi - depth .. y_hi."""
    s = _solid(profile, 0.0, depth)          # 2D y -> Z after rotation, extrusion -> -y
    return s.rotate([90.0, 0.0, 0.0]).translate([0.0, y_hi, 0.0])


def _frame(d: Dims, region: Region | None):
    """Return (outline, clip) where clip is None for the full case."""
    if region is None:
        return box(0, 0, d.outer, d.outer), None
    r0, r1 = region.rows[0], region.rows[-1]
    c0, c1 = region.cols[0], region.cols[-1]
    x0, y0, _, _ = d.cell_rect(r0, c0)
    _, _, x1, y1 = d.cell_rect(r1, c1)
    grid = box(x0, y0, x1, y1)
    return grid.buffer(3 * d.wall, join_style="mitre"), grid


def _geoms(d: Dims, region: Region | None):
    outline, grid = _frame(d, region)
    letters, dots, walls, notches = F.letters(d), F.dots(d), F.walls(d), F.notches(d)
    if grid is not None:
        hg = d.grid_wall / 2
        clip = grid.buffer(hg, join_style="mitre")
        ring = clip.difference(grid.buffer(-hg, join_style="mitre"))
        letters = letters.intersection(grid)
        dots = MultiPolygon()
        walls = unary_union([walls.intersection(clip), ring])
        # the strips run under the test piece's own left/right wall on every row: notch it there too
        nw, nh = d.grid_wall + 0.4, d.notch_w
        rows = sorted({r for r in range(L.ROWS) if grid.bounds[1] < d.row_center_y(r) < grid.bounds[3]})
        edge = [box(x - nw / 2, d.row_center_y(r) - nh / 2, x + nw / 2, d.row_center_y(r) + nh / 2)
                for r in rows for x in (grid.bounds[0], grid.bounds[2])]
        notches = unary_union([notches.intersection(clip), *edge])
    return outline, letters, dots, walls, notches


def black_body(d: Dims = DEFAULT, region: Region | None = None) -> trimesh.Trimesh:
    outline, letters, dots, walls, notches = _geoms(d, region)
    wall_top = d.face_t + d.chamber_depth
    ring = outline.difference(outline.buffer(-d.wall, join_style="mitre"))

    face = _solid(outline.difference(unary_union([letters, dots])), 0.0, d.face_t)
    grid = _solid(walls, d.face_t, wall_top) - _solid(notches, wall_top - d.notch_h, wall_top + 1.0)
    side_top = d.case_depth if region is None else wall_top
    body = face + grid + _solid(ring, 0.0, side_top)

    if region is None:
        for px, py in all_posts():
            body = body + m3.Manifold.cylinder(wall_top - d.face_t, d.post_d / 2, d.post_d / 2, 64) \
                .translate([px, py, d.face_t])
        for px, py in all_posts():   # drilled after all posts: some stand on a wall, which would refill the hole
            body = body - m3.Manifold.cylinder(d.pilot_depth + 1.0, d.pilot_d / 2, d.pilot_d / 2, 32) \
                .translate([px, py, wall_top - d.pilot_depth])
        zc = wall_top + d.plate_t + d.bay / 2
        x, dia = SENSOR_HOLE      # top wall: the cutter spans y -1 .. wall + 1
        body = body - _hole_cutter(_teardrop(x, zc, dia, d.case_depth - 1.0), d.wall + 1.0, d.wall + 2.0)
        # USB-C: centred 3.2 mm behind the back plate = the socket of the breakout lying flat on the
        # plate (1.6 mm PCB + half of the 3.2 mm socket); the plug's overmold reaches in through it
        x, w, h = USB_C
        zu, r = wall_top + d.plate_t + 3.2, h / 2
        usb = unary_union([box(x - w / 2 + r, zu - r, x + w / 2 - r, zu + r),
                           Point(x - w / 2 + r, zu).buffer(r, 48), Point(x + w / 2 - r, zu).buffer(r, 48)])
        body = body - _hole_cutter(usb, d.outer + 1.0, d.wall + 2.0)
    return _to_trimesh(body)


def white_body(d: Dims = DEFAULT, region: Region | None = None) -> trimesh.Trimesh:
    _, letters, dots, walls, _ = _geoms(d, region)
    grid = _frame(d, region)[1]
    shape = _solid(unary_union([letters, dots]), 0.0, d.face_t)
    if d.diffuser_t > 0:
        x0, y0, _, _ = d.cell_rect(0, 0)
        _, _, x1, y1 = d.cell_rect(L.ROWS - 1, L.COLS - 1)
        lit = [box(x0, y0, x1, y1)]
        for cx, cy in dot_centers(d).values():
            h = d.dot_box / 2 - d.grid_wall
            lit.append(box(cx - h, cy - h, cx + h, cy + h))
        area = unary_union(lit).difference(walls)
        if grid is not None:
            area = area.intersection(grid)
        else:
            area = area.difference(unary_union([Point(p).buffer(d.post_d / 2, 64) for p in all_posts()]))
        shape = shape + _solid(area, d.face_t, d.face_t + d.diffuser_t)
    return _to_trimesh(shape)
