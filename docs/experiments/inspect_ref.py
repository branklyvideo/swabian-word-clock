import sys, zipfile, re
import xml.etree.ElementTree as ET
z = zipfile.ZipFile(sys.argv[1])
raw = z.read("3D/3dmodel.model").decode("utf-8")
print(raw[:600].replace("\n", " "))
root = ET.fromstring(raw)
ns = {"m": root.tag.split("}")[0][1:]}
for md in root.findall("m:metadata", ns): print("META", md.get("name"), (md.text or "")[:80])
res = root.find("m:resources", ns)
for child in res:
    tag = child.tag.split("}")[1]
    if tag != "object":
        print("RES", tag, {k: v for k, v in child.attrib.items()}, [ (c.tag.split('}')[1], dict(c.attrib)) for c in child][:6]); continue
    mesh = child.find("m:mesh", ns)
    comps = child.find("m:components", ns)
    info = dict(child.attrib)
    if mesh is not None:
        vs = mesh.find("m:vertices", ns); ts = mesh.find("m:triangles", ns)
        xs = [float(v.get("x")) for v in vs]; ys = [float(v.get("y")) for v in vs]; zs = [float(v.get("z")) for v in vs]
        print("OBJ", info, f"verts {len(xs)} tris {len(ts)} x {min(xs):.2f}..{max(xs):.2f} y {min(ys):.2f}..{max(ys):.2f} z {min(zs):.3f}..{max(zs):.3f}")
    if comps is not None:
        print("OBJ", info, "components", [dict(c.attrib) for c in comps])
for it in root.find("m:build", ns): print("BUILD", dict(it.attrib))
