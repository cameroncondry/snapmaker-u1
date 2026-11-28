"""Read-only checks of generated interfaces and export agreement."""

from pathlib import Path
import json
import math
import zipfile
import xml.etree.ElementTree as ET
import cadquery as cq
import trimesh
import numpy as np
from build_model import (
    saddle,
    compact_coupon,
    box,
    CHANNEL,
    leg,
    key,
    PLATE_MIN,
    PLATE_MAX,
    DIAGONAL_SUM,
)
import importlib.util
import sys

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
assert overlap(s, box(18.8, 20, 0.1, (7.7, 75, 16.8))) < 1e-5
assert abs(s.val().BoundingBox().zlen - 17) < 1e-6
assert abs(s.val().BoundingBox().xlen - (PLATE_MAX - PLATE_MIN)) < 1e-6
# Probe the removed edge bands rather than trusting a selection predicate.
for x, y in [
    (39, PLATE_MIN + 0.1),
    (60, DIAGONAL_SUM - 60 - 0.14),
    (PLATE_MAX - 0.1, 0),
]:
    assert overlap(s, box(0.04, 0.04, 0.04, (x, y, 4.88))) < 1e-7
    assert overlap(s, box(0.04, 0.04, 0.04, (x, y, 0.08))) < 1e-7
    assert overlap(s, box(0.04, 0.04, 0.04, (x, y, 2.5))) > 0.00005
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
expected_area = 32 * 32 - 2 * 2 * 2
for height in (60, 65, 70, 150, 155, 160):
    section = l.intersect(box(40, 40, 1, (27, 27, height)))
    assert abs(sum(x.Volume() for x in section.solids().vals()) - expected_area) < 1e-4
# Measure actual contact thresholds against side and diagonal faces.
k = key(0)
for direction in [(1, 0), (0, 1), (1 / math.sqrt(2), 1 / math.sqrt(2))]:
    assert (
        overlap(s, k.translate((direction[0] * 0.249, direction[1] * 0.249, 0))) < 1e-5
    )
    assert (
        overlap(s, k.translate((direction[0] * 0.251, direction[1] * 0.251, 0))) > 1e-5
    )
# Delivered coupon and full leg must use the same key, unlike old rounded versions.
leg_key = l.intersect(box(40, 40, 5, (27, 27, 205))).translate((0, 0, -205))
assert abs(sum(v.Volume() for v in leg_key.solids().vals()) - k.val().Volume()) < 1e-5
# No curved faces in the new plate/key/post: all are planar chamfers.
for part in (s, l):
    for face in part.faces().vals():
        verts, _ = face.tessellate(0.01)
        points = np.array([v.toTuple() for v in verts])
        centered = points - points.mean(axis=0)
        _, _, basis = np.linalg.svd(centered, full_matrices=False)
        assert np.max(np.abs(centered @ basis[-1])) < 1e-6, face.Center().toTuple()

step = cq.importers.importStep(str(root / "tote-topper-210-assembly.step"))
assert step.val().isValid()
step_volume = sum(x.Volume() for x in step.solids().vals())
v = json.loads((root / "validation.json").read_text())
mesh_volume = sum(
    v[n]["solid_volume_mm3"] for n in ["01-corner-fit-saddle", "03-leg-U1-print-four"]
)
assert abs(step_volume - mesh_volume) / step_volume < 0.001


# Compare actual solids with the preserved revision, not just parameter values.
spec = importlib.util.spec_from_file_location(
    "baseline_r04", root.parent / "revision-04/build_model.py"
)
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
previous = old.saddle()
regions = {
    "socket_neighborhood": box(40, 40, 5, (27, 27, 0)),
    "central_channel_roots": box(40, 20, 12, (7.7, 75, 5)),
    "rim_seating_strip": box(15.4, 30, 4, (7.7, 75, 0.5)),
}
for name, region in regions.items():
    before, after = previous.intersect(region), s.intersect(region)
    difference = sum(x.Volume() for x in before.cut(after).solids().vals())
    difference += sum(x.Volume() for x in after.cut(before).solids().vals())
    assert difference < 1e-5, (name, difference)
for filename in (
    "00-compact-rim-test.stl",
    "02-post-key-fit-test.stl",
    "03-leg-U1-print-four.stl",
):
    a, b = trimesh.load_mesh(root / filename), trimesh.load_mesh(
        root.parent / "revision-04" / filename
    )
    assert np.array_equal(a.vertices, b.vertices) and np.array_equal(
        a.faces, b.faces
    ), filename
metrics = {
    "previous_saddle_volume_mm3": previous.val().Volume(),
    "revised_saddle_volume_mm3": s.val().Volume(),
    "volume_reduction_percent": 100 * (1 - s.val().Volume() / previous.val().Volume()),
    "verified_unchanged_regions": list(regions),
    "plate_size_mm": s.val().BoundingBox().xlen,
    "physical_strength_verified": False,
    "sliced_toolpaths_verified": False,
}
if "--write-report" in sys.argv:
    (root / "comparison.json").write_text(json.dumps(metrics, indent=2) + "\n")
print(
    "PASS: unchanged socket neighborhood, central guide roots, rim seating strips, compact coupon, post key and full leg"
)
print(json.dumps(metrics, indent=2))

print(
    "PASS: clear fitted throat, rejecting oversize rim, open top lead-in, 12 mm guides, derived plate boundary, STL/3MF dimensions and volume, STEP volume agreement, filled post sections and 0.25 mm side/diagonal clearance and matching new post key"
)
