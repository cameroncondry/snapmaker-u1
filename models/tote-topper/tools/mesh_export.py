"""Export checked neutral printable geometry in millimeters."""

import xml.etree.ElementTree as ET
import zipfile
import cadquery as cq
import trimesh


def export(folder, name, p, limit=(270, 270, 270)):
    assert len(p.solids().vals()) == 1 and p.val().isValid(), name
    path = folder / (name + ".stl")
    cq.exporters.export(p, str(path), tolerance=0.04, angularTolerance=0.1)
    m = trimesh.load_mesh(path)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0, name
    assert all(m.extents[i] <= limit[i] for i in range(3)), (name, m.extents)
    assert abs(m.bounds[0, 2]) < 0.001, (name, m.bounds)
    # Neutral geometry-only 3MF, not a printer preset or sliced job.
    positioned = m.copy()
    positioned.apply_translation([-m.bounds[0, 0] + 10, -m.bounds[0, 1] + 10, 0])
    ns = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
    root = ET.Element("model", xmlns=ns, unit="millimeter")
    resources = ET.SubElement(root, "resources")
    obj = ET.SubElement(resources, "object", id="1", type="model", name=name)
    mesh = ET.SubElement(obj, "mesh")
    vertices = ET.SubElement(mesh, "vertices")
    triangles = ET.SubElement(mesh, "triangles")
    for v in positioned.vertices:
        ET.SubElement(
            vertices, "vertex", **{k: str(float(a)) for k, a in zip(["x", "y", "z"], v)}
        )
    for f in positioned.faces:
        ET.SubElement(
            triangles,
            "triangle",
            **{k: str(int(a)) for k, a in zip(["v1", "v2", "v3"], f)},
        )
    ET.SubElement(ET.SubElement(root, "build"), "item", objectid="1")
    with zipfile.ZipFile(folder / (name + ".3mf"), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(
            "3D/3dmodel.model",
            ET.tostring(root, encoding="utf-8", xml_declaration=True),
        )
        z.writestr(
            "[Content_Types].xml",
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
        )
        z.writestr(
            "_rels/.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
        )
    return {
        "bounds_mm": m.bounds.tolist(),
        "size_mm": m.extents.tolist(),
        "solid_volume_mm3": m.volume,
        "watertight": True,
        "cad_valid": True,
    }
