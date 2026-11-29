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
    post_test,
    HEIGHT,
    POST_TEST_HEIGHT,
    PLATE_MIN,
    PLATE_MAX,
    DIAGONAL_SUM,
)
import importlib.util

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
    position = np.array([10 - mesh.bounds[0, 0], 10 - mesh.bounds[0, 1], 0])
    assert np.allclose(mesh.vertices + position, other.vertices, rtol=0, atol=1e-5)
    assert np.array_equal(mesh.faces, other.faces), stl.name
    assert abs(mesh.volume - other.volume) < 0.01, stl.name

# Filled post sections at both former keyhole heights; reject hidden pocket remnants.
l = leg()
expected_area = 32 * 32 - 2 * 2 * 2
for height in (60, 65, 70, 150, 155, 160):
    section = l.intersect(box(40, 40, 1, (27, 27, height)))
    assert abs(sum(x.Volume() for x in section.solids().vals()) - expected_area) < 1e-4
# Measure actual contact thresholds against side and diagonal faces.
k = key(0)
for i in range(8):
    angle = i * math.pi / 4
    direction = (math.cos(angle), math.sin(angle))
    assert (
        overlap(s, k.translate((direction[0] * 0.099, direction[1] * 0.099, 0))) < 1e-5
    )
    assert (
        overlap(s, k.translate((direction[0] * 0.101, direction[1] * 0.101, 0))) > 1e-5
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


# Compare the printed rim-fit baseline and quantify the leg change.
spec = importlib.util.spec_from_file_location(
    "baseline_r05", root.parent / "revision-05/build_model.py"
)
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)


def symmetric_difference(a, b):
    return sum(
        solid.Volume()
        for part in (a.cut(b), b.cut(a))
        for solid in part.solids().vals()
    )


assert symmetric_difference(old.saddle(), s) < 1e-5
assert symmetric_difference(old.compact_coupon(), c) < 1e-5
lower_leg = box(120, 120, 205, (27, 27, 0))
assert (
    symmetric_difference(old.leg().intersect(lower_leg), l.intersect(lower_leg)) < 1e-5
)

# A centered 5 mm key inserts from the underside and seats at zero offset.
for z in (-5, -4, -3, -2, -1, -0.5, 0):
    assert overlap(s, k.translate((0, 0, z))) < 1e-5, z

test = post_test(l)
test_mesh = trimesh.load_mesh(root / "02-post-key-fit-test.stl")
assert np.allclose(test_mesh.extents, [32, 32, 10], atol=1e-5)
assert abs(test_mesh.volume - test.val().Volume()) < 0.01
assert np.min(test_mesh.vertices[:, 2]) == 0
assert test_mesh.is_watertight and test_mesh.is_winding_consistent
assert len(test_mesh.split()) == 1
# Check exported bed footprint and both sides of the actual post-to-key change.
for height, expected_width in ((0.1, 32), (4.999, 31.002), (5.001, 24.30)):
    section = test_mesh.section(plane_origin=(27, 27, height), plane_normal=(0, 0, 1))
    assert np.allclose(section.extents[:2], expected_width, atol=1e-4), height

assert POST_TEST_HEIGHT == 10
assert (
    symmetric_difference(
        test.translate((0, 0, HEIGHT - POST_TEST_HEIGHT)),
        l.intersect(box(32, 32, 10, (27, 27, 200))),
    )
    < 1e-5
)
print(
    "PASS: revision 05 rim fit geometry preserved, 0.10 mm clearance on all eight faces, centered insertion, exact top 10 mm of leg, preserved leg below shoulder, STL/3MF and assembly STEP agreement"
)
