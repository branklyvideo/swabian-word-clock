"""Write a multi-part 3MF that PrusaSlicer opens as one object with one part per material.

All parts go into a single 3MF object; PrusaSlicer's own metadata file
(Metadata/Slic3r_PE_model.config) splits its triangles back into named
parts and assigns each part to an extruder/toolhead. Coordinates are kept
as-is (print coordinates, mm).
"""
import zipfile
from xml.sax.saxutils import quoteattr

import trimesh

_CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
 <Default Extension="config" ContentType="text/xml"/>
</Types>
"""

_RELS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
"""


def _model_xml(name: str, parts: list[tuple[str, trimesh.Trimesh, int]]) -> str:
    verts, tris, offset = [], [], 0
    for _, mesh, _ in parts:
        verts += [f'<vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in mesh.vertices]
        tris += [f'<triangle v1="{a + offset}" v2="{b + offset}" v3="{c + offset}"/>' for a, b, c in mesh.faces]
        offset += len(mesh.vertices)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06">\n'
        ' <metadata name="slic3rpe:Version3mf">1</metadata>\n'
        f' <resources>\n  <object id="1" name={quoteattr(name)} type="model">\n   <mesh>\n'
        '    <vertices>\n' + "\n".join(verts) + '\n    </vertices>\n'
        '    <triangles>\n' + "\n".join(tris) + '\n    </triangles>\n'
        '   </mesh>\n  </object>\n </resources>\n'
        ' <build>\n  <item objectid="1" printable="1"/>\n </build>\n</model>\n'
    )


def _config_xml(name: str, parts: list[tuple[str, trimesh.Trimesh, int]]) -> str:
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<config>',
             ' <object id="1" instances_count="1">',
             f'  <metadata type="object" key="name" value={quoteattr(name)}/>']
    first = 0
    for part_name, mesh, extruder in parts:
        last = first + len(mesh.faces) - 1
        lines += [f'  <volume firstid="{first}" lastid="{last}">',
                  f'   <metadata type="volume" key="name" value={quoteattr(part_name)}/>',
                  '   <metadata type="volume" key="volume_type" value="ModelPart"/>',
                  f'   <metadata type="volume" key="extruder" value="{extruder}"/>',
                  '  </volume>']
        first = last + 1
    lines += [' </object>', '</config>', '']
    return "\n".join(lines)


def write_3mf(path, name: str, parts: list[tuple[str, trimesh.Trimesh, int]]) -> None:
    """parts: (part name, mesh, extruder number starting at 1), in order."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", _CONTENT_TYPES)
        z.writestr("_rels/.rels", _RELS)
        z.writestr("3D/3dmodel.model", _model_xml(name, parts))
        z.writestr("Metadata/Slic3r_PE_model.config", _config_xml(name, parts))
