"""Validate the printable parts and how they mate with the existing plate."""

from itertools import combinations
import math
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import cadquery as cq
import numpy as np
import trimesh

from build_model import (
    BASE_Z,
    BED_CORNER,
    BOTTOM_SOCKET_DEPTH,
    CENTER,
    KEEPER_X,
    LOCATOR_RECESS,
    OUT,
    PIN_Z,
    PLATE_BASELINE,
    POST_WIDTH,
    SEAT_Z,
    SLOT_DEPTH,
    SLOT_WIDTH,
    SOCKET_WIDTH,
    TOP_ENGAGEMENT,
    as_printed_side,
    assembly_parts,
    base_peg,
    box,
    model_parts,
    pin_pose,
    prior,
)


def volume(part):
    return sum(solid.Volume() for solid in part.solids().vals())


def overlap(first, second):
    return volume(first.intersect(second))


def unchanged_exports():
    for name in ("00-compact-rim-test", "01-corner-fit-saddle"):
        for suffix in (".stl", ".3mf"):
            file = name + suffix
            assert (OUT / file).read_bytes() == (
                PLATE_BASELINE / file
            ).read_bytes(), file


def check_assembly():
    parts = assembly_parts()
    for (first_name, first), (second_name, second) in combinations(parts.items(), 2):
        assert overlap(first, second) < 1e-5, (first_name, second_name)

    post, base, locator, plate, pin = (
        parts[n] for n in ("post", "base", "locator", "plate", "pin")
    )
    plug = base_peg()
    # A centered 0.099 mm move clears each flat. At 0.101 mm interference starts.
    for ux, uy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        assert overlap(post, plug.translate((ux * 0.099, uy * 0.099, 0))) < 1e-5
        assert overlap(post, plug.translate((ux * 0.101, uy * 0.101, 0))) > 1e-5
        assert overlap(post, locator.translate((ux * 0.099, uy * 0.099, 0))) < 1e-5
        assert overlap(post, locator.translate((ux * 0.101, uy * 0.101, 0))) > 1e-5

    # Seat and remove with the pin out. The existing plate seats from above.
    for rise in (0.0, 0.1, 1, 3, 6, 11, 15, 16):
        assert overlap(base, post.translate((0, 0, rise))) < 1e-5, rise
        assert overlap(post, locator.translate((0, 0, rise))) < 1e-5, rise
        assert overlap(locator, plate.translate((0, 0, rise))) < 1e-5, rise
    assert math.isclose(post.val().BoundingBox().zmax, SEAT_Z, abs_tol=1e-5)
    assert math.isclose(plate.val().BoundingBox().zmin, SEAT_Z, abs_tol=1e-5)
    assert math.isclose(
        locator.val().BoundingBox().zmin, SEAT_Z - TOP_ENGAGEMENT, abs_tol=1e-5
    )
    assert math.isclose(
        plate.val().BoundingBox().zmin + prior.FLOOR - locator.val().BoundingBox().zmax,
        LOCATOR_RECESS,
        abs_tol=1e-5,
    )
    # Deliberate 0.01 mm penetration approximates the actual footprint of
    # the two bearing faces. Zero nominal overlap alone would allow a gap.
    probe_depth = 0.01
    top_area = overlap(post, plate.translate((0, 0, -probe_depth))) / probe_depth
    base_area = overlap(base, post.translate((0, 0, -probe_depth))) / probe_depth
    assert min(top_area, base_area) > 1000, (top_area, base_area)
    print(
        f"PASS: bearing footprint probes, plate {top_area:.1f} mm², base {base_area:.1f} mm²"
    )
    # The largest entering section clears the floor by a measurable axial gap.
    floor_probe = box(
        SOCKET_WIDTH - 0.01,
        SOCKET_WIDTH - 0.01,
        0.25,
        BASE_Z + BOTTOM_SOCKET_DEPTH - 0.3,
    )
    assert overlap(base, floor_probe) < 1e-5
    assert overlap(post, floor_probe) < 1e-5

    # Try the pin along its real diagonal approach, then prove it blocks lift.
    for distance in (-75, -40, -20, -8, -2, 0):
        d = distance / math.sqrt(2)
        moved = pin.translate((d, d, 0))
        assert overlap(base, moved) < 1e-5
        assert overlap(post, moved) < 1e-5
    assert overlap(pin, post.translate((0, 0, 3))) > 1
    assert overlap(base, pin.translate((0, 0, 3))) > 1
    keeper = cq.Workplane("XY").center(KEEPER_X, 0).circle(1.75 / 2).extrude(20)
    keeper = keeper.translate((0, 0, -10)).rotate((0, 0, 0), (1, 0, 0), 45)
    keeper = pin_pose(keeper)
    assert overlap(pin, keeper) < 1e-5 and overlap(post, keeper) < 1e-5
    d = -5 / math.sqrt(2)
    assert overlap(post, keeper.translate((d, d, 0))) > 1

    # Both slots run to the top. Leave material between the panel and socket.
    outside = CENTER + POST_WIDTH / 2
    for angle in (0, 90, 180, 270):
        for width, depth, expected in (
            (SLOT_WIDTH - 0.01, SLOT_DEPTH - 0.01, angle in (180, 270)),
            (SLOT_WIDTH + 0.05, SLOT_DEPTH - 0.01, True),
            (SLOT_WIDTH - 0.01, SLOT_DEPTH + 0.1, True),
        ):
            probe = prior.box(
                depth + 0.01,
                width,
                SEAT_Z - BASE_Z + 3,
                (outside - (depth - 0.01) / 2, CENTER, BASE_Z),
            )
            probe = probe.rotate((CENTER, CENTER, 0), (CENTER, CENTER, 1), angle)
            assert (overlap(post, probe) > 1e-5) == expected, (angle, width, depth)

    assert math.isclose(PIN_Z - BASE_Z, 7.5)
    step = cq.importers.importStep(str(OUT / "tote-topper-210-assembly.step"))
    assert step.val().isValid() and len(step.solids().vals()) == 5
    assert math.isclose(
        volume(step),
        sum(volume(part) for part in parts.values()),
        rel_tol=1e-6,
        abs_tol=0.05,
    )


def check_meshes():
    for name, part in model_parts().items():
        mesh = trimesh.load_mesh(OUT / (name + ".stl"))
        assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume > 0
        assert len(mesh.split()) == 1 and abs(mesh.bounds[0, 2]) < 1e-4, name
        assert math.isclose(mesh.volume, volume(part), rel_tol=5e-5, abs_tol=0.05), name
        with ZipFile(OUT / (name + ".3mf")) as package:
            xml = ET.fromstring(package.read("3D/3dmodel.model"))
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
            assert np.isclose(mesh.extents[0], 180, atol=1e-4)
            bed = mesh.vertices[abs(mesh.vertices[:, 2]) < 1e-5]
            assert np.isclose(np.ptp(bed[:, 1]), BED_CORNER * math.sqrt(2), atol=1e-4)
            # Check direction on the loaded CAD transform, using a long witness
            # aligned to the pin's installed axis and kept at the origin.
            witness = as_printed_side(pin_pose(prior.box(50, 1, 1, (0, 0, 0))))
            assert witness.val().BoundingBox().zlen > 49.9
            assert witness.val().BoundingBox().xlen < 1.01


if __name__ == "__main__":
    unchanged_exports()
    check_assembly()
    check_meshes()
    print(
        "PASS: preserved plate, seated keyed joints, pin and keeper, two grooves, bed contact and export agreement"
    )
