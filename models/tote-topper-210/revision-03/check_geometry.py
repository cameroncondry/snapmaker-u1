"""Read-only checks of generated interfaces and export agreement."""

from pathlib import Path
import json
import math
import zipfile
import xml.etree.ElementTree as ET
import cadquery as cq
import trimesh
import numpy as np
from build_model import saddle, compact_coupon, box, CHANNEL, leg

root = Path(__file__).parent
s = saddle()
c = compact_coupon()


def overlap(a, b):
    return sum(x.Volume() for x in a.intersect(b).solids().vals())


# Nominal rim envelope must remain unobstructed through the full guide height.
probe = box(15.4, 30, 12, (7.7, 75, 5))
assert overlap(s, probe) < 1e-5
assert overlap(s, probe.rotate((0, 0, 0), (0, 0, 1), 90).mirror("YZ")) < 1e-5
assert overlap(c, box(15.4, 18, 12, (7.7, 0, 5))) < 1e-5
# A wider rim must interfere below the entrance flare: detects accidental loosening.
assert overlap(s, box(15.8, 20, 7, (7.7, 75, 6))) > 10
# The upper entrance really opens up at both faces.
assert overlap(s, box(16.8, 20, 0.1, (7.7, 75, 16.8))) < 1e-5
assert abs(s.val().BoundingBox().zlen - 17) < 1e-6
assert abs(s.val().BoundingBox().xlen - 102) < 1e-6
for stl in root.glob("*.stl"):
    mesh = trimesh.load_mesh(stl)
    with zipfile.ZipFile(stl.with_suffix(".3mf")) as archive:
        tree = ET.fromstring(archive.read("3D/3dmodel.model"))
    vertices = [
        [float(v.attrib[k]) for k in ("x", "y", "z")]
        for v in tree.iter()
        if v.tag.endswith("}vertex")
    ]
    faces = [
        [int(v.attrib[k]) for k in ("v1", "v2", "v3")]
        for v in tree.iter()
        if v.tag.endswith("}triangle")
    ]
    other = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
    assert np.allclose(mesh.extents, other.extents, atol=1e-4), stl.name
    assert abs(mesh.volume - other.volume) < 0.01, stl.name

# Filled post sections at both former keyhole heights; reject hidden pocket remnants.
l = leg()
expected_area = 32 * 32 - (4 - math.pi) * 2 * 2
for height in (60, 65, 70, 150, 155, 160):
    section = l.intersect(box(40, 40, 1, (27, 27, height)))
    assert abs(sum(x.Volume() for x in section.solids().vals()) - expected_area) < 1e-4
# The actual exported key test must be geometrically unchanged from revision 02.
new_key = trimesh.load_mesh(root / "02-post-key-fit-test.stl")
old_key = trimesh.load_mesh(root.parent / "revision-02/02-post-key-fit-test.stl")
assert np.allclose(new_key.bounds, old_key.bounds, atol=1e-6)
assert abs(new_key.volume - old_key.volume) < 1e-5
assert np.array_equal(new_key.vertices, old_key.vertices)

step = cq.importers.importStep(str(root / "tote-topper-210-assembly.step"))
assert step.val().isValid()
step_volume = sum(x.Volume() for x in step.solids().vals())
v = json.loads((root / "validation.json").read_text())
mesh_volume = sum(
    v[n]["solid_volume_mm3"] for n in ["01-corner-fit-saddle", "03-leg-U1-print-four"]
)
assert abs(step_volume - mesh_volume) / step_volume < 0.001
print(
    "PASS: clear fitted throat, rejecting oversize rim, open top lead-in, 12 mm guides, 102 mm plate, STL/3MF dimensions and volume, STEP volume agreement, filled post sections and unchanged post key"
)
