import xml.etree.ElementTree as ET
import zipfile

import trimesh

from clock.export3mf import write_3mf

CORE = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"


def _parts():
    a = trimesh.creation.box(extents=[10, 10, 2])
    b = trimesh.creation.box(extents=[4, 4, 2])
    b.apply_translation([20, 0, 0])
    return a, b


def test_one_object_with_all_triangles(tmp_path):
    a, b = _parts()
    path = tmp_path / "t.3mf"
    write_3mf(path, "demo", [("black", a, 1), ("white", b, 2)])
    with zipfile.ZipFile(path) as z:
        assert {"[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model",
                "Metadata/Slic3r_PE_model.config"} <= set(z.namelist())
        model = ET.fromstring(z.read("3D/3dmodel.model"))
    objects = model.findall(f"{CORE}resources/{CORE}object")
    assert len(objects) == 1
    tris = objects[0].findall(f"{CORE}mesh/{CORE}triangles/{CORE}triangle")
    verts = objects[0].findall(f"{CORE}mesh/{CORE}vertices/{CORE}vertex")
    assert len(tris) == len(a.faces) + len(b.faces)
    assert len(verts) == len(a.vertices) + len(b.vertices)
    # second part's triangles index the second part's vertices
    assert min(int(t.get("v1")) for t in tris[len(a.faces):]) == len(a.vertices)


def test_volumes_carry_ranges_names_and_extruders(tmp_path):
    a, b = _parts()
    path = tmp_path / "t.3mf"
    write_3mf(path, "demo", [("black", a, 1), ("white", b, 2)])
    with zipfile.ZipFile(path) as z:
        cfg = ET.fromstring(z.read("Metadata/Slic3r_PE_model.config"))
    vols = cfg.findall("object/volume")
    meta = [{m.get("key"): m.get("value") for m in v.findall("metadata")} for v in vols]
    assert [(v.get("firstid"), v.get("lastid")) for v in vols] == [
        ("0", str(len(a.faces) - 1)),
        (str(len(a.faces)), str(len(a.faces) + len(b.faces) - 1)),
    ]
    assert [(m["name"], m["extruder"]) for m in meta] == [("black", "1"), ("white", "2")]


def test_coordinates_are_kept(tmp_path):
    a, b = _parts()
    path = tmp_path / "t.3mf"
    write_3mf(path, "demo", [("black", a, 1), ("white", b, 2)])
    with zipfile.ZipFile(path) as z:
        model = ET.fromstring(z.read("3D/3dmodel.model"))
    xs = [float(v.get("x")) for v in model.iter(f"{CORE}vertex")]
    assert min(xs) == -5.0 and max(xs) == 22.0
