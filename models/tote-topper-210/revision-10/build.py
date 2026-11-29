"""Build the replaceable revision 10 locator and its comparison plate, in mm."""

import json
from itertools import combinations
from math import isclose, sqrt
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as ET

import cadquery as cq
import numpy as np
import trimesh

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "revision-09"))
import design as r9

PRODUCTION = r9.Fit(plate=0.05)
TESTS = (
    ("04-plate-locator-0p05", PRODUCTION),
    ("test-plate-locator-0p00", r9.Fit(plate=0)),
)
PAIR = OUT / "mini-locator-fit-pair.3mf"
MODEL = "3D/3dmodel.model"
NS = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"


def write_pair():
    """Wrap both named print meshes in one build item so arranging keeps the order."""
    ET.register_namespace("", NS[1:-1])
    for i, (name, _) in enumerate(TESTS, 1):
        with ZipFile(OUT / (name + ".3mf")) as src:
            model = ET.fromstring(src.read(MODEL))
            if i == 1:
                root = model
                resources = root.find(NS + "resources")
                other_files = {p: src.read(p) for p in src.namelist() if p != MODEL}
            else:
                obj = model.find(".//" + NS + "object")
                obj.set("id", str(i))
                resources.append(obj)
    group = ET.SubElement(
        resources,
        NS + "object",
        id="3",
        type="model",
        name="Left 0.05 mm - Right 0.00 mm",
    )
    components = ET.SubElement(group, NS + "components")
    for obj, x in zip(resources.findall(NS + "object")[:2], (72, 108)):
        vertices = np.array(
            [[float(v.get(k)) for k in "xyz"] for v in obj.iter(NS + "vertex")]
        )
        mid = (vertices.min(axis=0) + vertices.max(axis=0)) / 2
        ET.SubElement(
            components,
            NS + "component",
            objectid=obj.get("id"),
            transform=f"1 0 0 0 1 0 0 0 1 {x-mid[0]} {90-mid[1]} 0",
        )
    root.find(".//" + NS + "item").set("objectid", "3")
    with ZipFile(PAIR, "w", ZIP_DEFLATED) as dst:
        for path, data in other_files.items():
            dst.writestr(path, data)
        dst.writestr(MODEL, ET.tostring(root, encoding="utf-8", xml_declaration=True))


def volume(part):
    return sum(s.Volume() for s in part.solids().vals())


def verify_locator(name, fit, plate, post):
    part = r9.locator(fit)
    installed = part.translate((0, 0, r9.SEAT_Z - r9.UPPER_DEPTH))
    for rise in (0, 0.2, 2, 4.5, 8):
        assert volume(installed.intersect(plate.translate((0, 0, rise)))) < 1e-6
    assert volume(installed.intersect(post)) < 1e-6
    for level, body, gap, angles in (
        (2, plate, fit.plate, 8),
        (-5, post, fit.upper_post, 4),
    ):
        section = installed.intersect(r9.r8.box(35, 35, 0.2, r9.SEAT_Z + level))
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        if angles == 8:
            dirs += [(x / sqrt(2), y / sqrt(2)) for x in (-1, 1) for y in (-1, 1)]
        for dx, dy in dirs:
            for shift, contact in [(max(0, gap - 0.002), False), (gap + 0.002, True)]:
                v = volume(
                    body.intersect(section.translate((dx * shift, dy * shift, 0)))
                )
                assert (v > 1e-6) == contact, (name, level, dx, dy, shift, v)
    mesh = trimesh.load_mesh(OUT / (name + ".stl"))
    assert mesh.is_volume and len(mesh.split()) == 1
    assert isclose(mesh.volume, volume(part), rel_tol=1e-5)
    widths = []
    for height in (5, 17):
        ring = mesh.section(plane_origin=[0, 0, height], plane_normal=[0, 0, 1])
        widths.append(round(float(np.ptp(ring.vertices[:, 0])), 4))
    assert np.allclose(widths, [24.30, 24.50 - 2 * fit.plate], atol=1e-4)
    return dict(
        post_width_mm=widths[0],
        plate_width_mm=widths[1],
        plate_gap_per_face_mm=fit.plate,
        height_mm=round(float(mesh.extents[2]), 4),
    )


def main():
    r9.r8.prior.OUT = OUT
    assembly = r9.assembled(PRODUCTION)
    measurements = {}
    for name, fit in TESTS:
        r9.r8.prior.export(name, r9.locator(fit), (180, 180, 180))
        measurements[name] = verify_locator(
            name, fit, assembly["plate"], assembly["post"]
        )
    write_pair()
    with ZipFile(PAIR) as archive:
        root = ET.fromstring(archive.read(MODEL))
    group_id = root.find(".//" + NS + "item").get("objectid")
    components = root.findall(
        f".//{NS}object[@id='{group_id}']/{NS}components/{NS}component"
    )
    assert len(components) == 2
    for (name, _), component, x in zip(TESTS, components, (72, 108)):
        obj = root.find(f".//{NS}object[@id='{component.get('objectid')}']")
        assert obj.get("name") == name
        transform = list(map(float, component.get("transform").split()))
        assert transform[:9] == [1, 0, 0, 0, 1, 0, 0, 0, 1]
        vertices = [[float(v.get(k)) for k in "xyz"] for v in obj.iter(NS + "vertex")]
        triangles = [
            [int(t.get(k)) for k in ("v1", "v2", "v3")]
            for t in obj.iter(NS + "triangle")
        ]
        m = trimesh.Trimesh(
            np.array(vertices) + transform[9:], triangles, process=False
        )
        ref = trimesh.load_mesh(OUT / (name + ".stl"))
        assert np.allclose(
            m.vertices - m.bounds[0], ref.vertices - ref.bounds[0]
        ) and np.array_equal(m.faces, ref.faces)
        assert np.allclose(m.extents, ref.extents) and isclose(
            m.volume, ref.volume, rel_tol=1e-7
        )
        assert np.allclose(m.bounds.mean(axis=0), [x, 90, 9.75])
    step = cq.Assembly(name="Tote Topper 210 revision 10")
    for name, part in assembly.items():
        step.add(part, name=name)
    path = OUT / "tote-topper-210-assembly.step"
    step.export(str(path))
    imported = cq.importers.importStep(str(path))
    assert imported.val().isValid() and len(imported.solids().vals()) == 5
    assert isclose(
        volume(imported), sum(volume(p) for p in assembly.values()), rel_tol=1e-6
    )
    for a, b in combinations(assembly.values(), 2):
        assert volume(a.intersect(b)) < 1e-6
    (OUT / "measurements.json").write_text(json.dumps(measurements, indent=2) + "\n")


if __name__ == "__main__":
    main()
