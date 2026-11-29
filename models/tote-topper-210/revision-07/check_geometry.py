"""Verify revision 07 against the generated solids and meshes."""

import math
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import cadquery as cq
import numpy as np
import trimesh

from build_model import BASELINE, OUT, BASE_HEIGHT, HEIGHT, FLOOR, CENTER, prior
from build_model import KEEPER_X, PIN_Z
from build_model import base_plug, centered_box, foot, model_parts, pin_installed, post


def volume(part):
    return sum(solid.Volume() for solid in part.solids().vals())


def overlap(a, b):
    return volume(a.intersect(b))


def same(a, b):
    return volume(a.cut(b)) + volume(b.cut(a)) < 1e-5


base, upright, pin = foot(), post(), pin_installed()
saddle = prior.saddle().translate((0, 0, HEIGHT - FLOOR))
components = [base, upright, pin, saddle]
for i, part in enumerate(components):
    for neighbor in components[i + 1 :]:
        assert overlap(part, neighbor) < 1e-5

# Tested plate and upper 10 mm of the printed revision 06 leg pair.
for name in ("00-compact-rim-test", "01-corner-fit-saddle"):
    for extension in (".stl", ".3mf"):
        file = name + extension
        assert (OUT / file).read_bytes() == (BASELINE / file).read_bytes()
cap = centered_box(44, 44, 10, 200)
assert same(upright.intersect(cap), prior.leg().intersect(cap))

plug = base_plug()
for i in range(8):
    angle = i * math.pi / 4
    direction = (math.cos(angle), math.sin(angle))
    for distance, limit in [(0.099, False), (0.101, True)]:
        interference = overlap(
            base, plug.translate((distance * direction[0], distance * direction[1], 0))
        )
        assert (interference > 1e-5) == limit, (direction, distance, interference)
for rise in (0, 0.1, 1, 3, 6, 10, 15):
    assert overlap(base, upright.translate((0, 0, rise))) < 1e-5
for offset in (-60, -45, -30, -15, -5, 0):
    translated = pin.translate((offset, 0, 0))
    assert overlap(base, translated) < 1e-5 and overlap(upright, translated) < 1e-5
assert overlap(pin, upright.translate((0, 0, 5))) > 1
assert overlap(base, pin.translate((0, 0, 5))) > 1

keeper = cq.Workplane("XY").center(KEEPER_X, 0).circle(1.75 / 2).extrude(20)
keeper = keeper.translate((0, 0, -10)).rotate((0, 0, 0), (1, 0, 0), 45)
keeper = keeper.translate((CENTER, CENTER, PIN_Z))
assert overlap(pin, keeper) < 1e-5 and overlap(base, keeper) < 1e-5
assert overlap(base, keeper.translate((-5, 0, 0))) > 1

# The 3.5 mm x 6 mm straight section fits a board fed past the exposed top
# then down to the stop. A wider strip or a deeper strip touches material.
for angle in (0, 90, 180, 270):
    for width, xmin, blocked in [
        (3.49, 43.01, False),
        (3.55, 43.01, True),
        (3.49, 42.90, True),
    ]:
        probe = prior.box(49.01 - xmin, width, 183, ((49.01 + xmin) / 2, CENTER, 25))
        rotated = probe.rotate((CENTER, CENTER, 0), (CENTER, CENTER, 1), angle)
        assert (overlap(upright, rotated) > 1e-5) == blocked, (
            angle,
            width,
            xmin,
            overlap(upright, rotated),
        )

for name, shape in model_parts().items():
    mesh = trimesh.load_mesh(OUT / (name + ".stl"))
    assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume > 0
    assert len(mesh.split()) == 1 and abs(mesh.bounds[0, 2]) < 1e-4
    assert math.isclose(
        mesh.volume, shape.val().Volume(), rel_tol=0.00005, abs_tol=0.05
    ), name
    assert np.allclose(
        mesh.extents,
        (
            shape.val().BoundingBox().xlen,
            shape.val().BoundingBox().ylen,
            shape.val().BoundingBox().zlen,
        ),
        atol=1e-4,
    )
    with ZipFile(OUT / (name + ".3mf")) as archive:
        xml = ET.fromstring(archive.read("3D/3dmodel.model"))
    vertices = [
        [float(v.attrib[k]) for k in "xyz"]
        for v in xml.iter()
        if v.tag.endswith("}vertex")
    ]
    faces = [
        [int(v.attrib[k]) for k in ("v1", "v2", "v3")]
        for v in xml.iter()
        if v.tag.endswith("}triangle")
    ]
    position = np.array([10 - mesh.bounds[0, 0], 10 - mesh.bounds[0, 1], 0])
    assert np.allclose(mesh.vertices + position, vertices, rtol=0, atol=1e-5)
    assert np.array_equal(mesh.faces, faces)
    if name == "03A-post-side-U1":
        assert np.isclose(mesh.extents[0], 199.7, atol=1e-4) and mesh.extents[2] < 65
    if name == "03B-base-upright":
        assert np.allclose(mesh.extents, (110, 110, BASE_HEIGHT), atol=1e-4)

step = cq.importers.importStep(str(OUT / "tote-topper-210-assembly.step"))
assert step.val().isValid() and len(step.solids().vals()) == 4
assert abs(volume(step) - sum(volume(part) for part in components)) < 0.05
print(
    "PASS: old plate exports and top interface, all four card tracks, base insertion and clearance, pin retention, STL/3MF agreement and assembled STEP"
)
