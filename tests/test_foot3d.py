import math

from clock.cover3d import FOOT_INSERTS
from clock.dims import DEFAULT as D
from clock.foot3d import FOOT_X0, foot_body

A = math.radians(15.0)
U = (math.sin(A), math.cos(A))       # along the tongue, i.e. up the leaning cover
N = (math.cos(A), -math.sin(A))      # through the tongue, away from the clock


def _pt(a, b, z):
    """a along the tongue, b through it, at width z: a print-coordinate point."""
    return [[a * U[0] + b * N[0], a * U[1] + b * N[1], z]]


def test_foot_is_watertight_and_sized():
    f = foot_body()
    assert f.is_watertight and f.is_volume
    ex = f.extents
    assert abs(ex[0] - 70.0) < 0.01 and abs(ex[1] - 40.0 * math.cos(A)) < 0.01 and abs(ex[2] - 40.0) < 0.01
    assert abs(f.bounds[0][0]) < 1e-6 and abs(f.bounds[0][1]) < 1e-6    # the corner is at X = Y = 0


def test_foot_angle_is_75_degrees():
    f = foot_body()
    assert f.contains(_pt(25, 1, 10))[0]               # inside the tongue
    assert not f.contains(_pt(25, -1, 10))[0]          # where the clock's cover is
    assert f.contains([[50, 2.5, 10]])[0]              # the sole
    assert not f.contains([[50, 6, 10]])[0]


def test_foot_holes_match_cover_inserts():
    f = foot_body()
    along = D.outer - FOOT_INSERTS[0][1]               # 20 mm up the cover from its bottom edge
    for x, _ in FOOT_INSERTS:
        assert not f.contains(_pt(along, 2.5, x - FOOT_X0))[0], x
    assert f.contains(_pt(along, 2.5, 14))[0]          # between the two holes


def test_foot_stays_out_of_the_cover():
    # nothing of the foot may lie on the clock's side of the cover line, or it can't seat flat
    f = foot_body()
    for a in (1.0, 2.0, 3.0, 4.0, 5.0, 10.0, 30.0):
        for z in (2.0, 10.0, 20.0, 30.0, 38.0):
            assert not f.contains(_pt(a, -0.2, z))[0], (a, z)


def test_foot_prints_without_floating_parts():
    # lying on its side, no surface may face down in mid-air; only the tops of the two
    # small horizontal screw holes do (about 13 mm2 each)
    f = foot_body()
    down = (f.face_normals[:, 2] < -0.7) & (f.triangles_center[:, 2] > 0.1)
    assert f.area_faces[down].sum() < 60.0
