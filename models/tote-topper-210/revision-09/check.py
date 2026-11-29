"""Check physical interfaces on the actual B-reps and reimport the delivered files."""

from dataclasses import replace
from itertools import combinations
from math import sqrt, isclose
import json
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import numpy as np
import trimesh
from design import (
    OUT,
    BASE_Z,
    SEAT_Z,
    C,
    ENGAGE,
    POST,
    PIN,
    SLOT,
    SLOT_DEPTH,
    SOCKET,
    FLEX_ROOT,
    Fit,
    assembled,
    lock_pin,
    pin_frame,
    print_parts,
    r8,
    cq,
)

PLATE = OUT.parent / "revision-06"


def volume(p):
    return sum(s.Volume() for s in p.solids().vals())


def overlap(a, b):
    return volume(a.intersect(b))


def section(p, w, z):
    return p.intersect(r8.box(w, w, 0.2, z))


def outcomes(body, insert, c, directions):
    for x, y in directions:
        for d, expected in ((c - 0.002, False), (c + 0.002, True)):
            v = overlap(body, insert.translate((x * d, y * d, 0)))
            assert (v > 1e-6) == expected, (x, y, c, d, v)


def check_dimensions(parts, fit):
    base, leg, top, plate = [parts[k] for k in ("base", "post", "locator", "plate")]
    flats = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    diag = [(x / sqrt(2), y / sqrt(2)) for x in (-1, 1) for y in (-1, 1)]
    for body, insert, c, dirs in (
        (leg, section(base, 38, BASE_Z + 15), fit.lower, flats),
        (leg, section(top, 38, SEAT_Z - 6), fit.upper_post, flats),
        (plate, section(top, 38, SEAT_Z + 2), fit.plate, flats + diag),
    ):
        outcomes(body, insert, c, dirs)
    for gap, x, face_width, directions in [
        (fit.pin, 0, PIN, [(0, 1), (1, 0)]),
        (fit.head, -19.0, 8.8, [(-1, 0)]),
        (fit.pocket, 10.2, 6, [(1, 0)]),
    ]:
        # Test the center of the faces away from shoulder stops and retraction ramps.
        for y, z in directions:
            for d, expected in ((gap - 0.01, False), (gap + 0.01, True)):
                probe = (
                    cq.Workplane("XY")
                    .box(0.1, 0.08, 0.08)
                    .translate(
                        (x, y * (face_width / 2 + d - 0.04), z * (PIN / 2 + d - 0.04))
                    )
                )
                probe = pin_frame(probe)
                v = sum(overlap(p, probe) for p in (base, leg))
                assert (v > 1e-9) == expected, (x, y, z, d, v)


def meshes(parts):
    for name, part in parts.items():
        stl = trimesh.load_mesh(OUT / (name + ".stl"))
        assert (
            len(stl.split()) == 1 and stl.is_watertight and stl.is_winding_consistent
        ), name
        assert isclose(stl.volume, volume(part), rel_tol=8e-5, abs_tol=0.05), name
        with ZipFile(OUT / (name + ".3mf")) as pkg:
            root = ET.fromstring(pkg.read("3D/3dmodel.model"))
        vertices = np.array(
            [[float(e.get(c)) for c in "xyz"] for e in root.findall(".//{*}vertex")]
        )
        faces = np.array(
            [
                [int(e.get(c)) for c in ("v1", "v2", "v3")]
                for e in root.findall(".//{*}triangle")
            ]
        )
        shift = [10 - stl.bounds[0, 0], 10 - stl.bounds[0, 1], 0]
        assert np.allclose(vertices, stl.vertices + shift) and np.array_equal(
            faces, stl.faces
        ), name
    for ext in ("3mf", "stl"):
        name = "01-corner-fit-saddle." + ext
        assert (OUT / name).read_bytes() == (PLATE / name).read_bytes()


def main():
    fit = Fit()
    a = assembled(fit)
    for (n, p), (m, q) in combinations(a.items(), 2):
        assert overlap(p, q) < 1e-5, (n, m)
    leg, base, plate, pin, top = [
        a[n] for n in ("post", "base", "plate", "pin", "locator")
    ]
    check_dimensions(a, fit)
    altered = replace(
        fit, lower=0.16, upper_post=0.13, plate=0.18, pin=0.22, head=0.26, pocket=0.37
    )
    check_dimensions(assembled(altered), altered)
    bearing = {
        "plate_mm2": overlap(leg, plate.translate((0, 0, -0.01))) / 0.01,
        "foot_mm2": overlap(base, leg.translate((0, 0, -0.01))) / 0.01,
    }
    assert min(bearing.values()) > 590, bearing
    for rise in (0, 0.5, 4.5, 15, 23, 25):
        assert overlap(base, leg.translate((0, 0, rise))) < 1e-5
        assert overlap(leg, top.translate((0, 0, rise))) < 1e-5
        assert overlap(top, plate.translate((0, 0, rise))) < 1e-5
    assert (
        overlap(pin, leg.translate((0, 0, 2))) > 1
        and overlap(base, pin.translate((0, 0, 2))) > 1
    )
    reversed_base = base.rotate((C, C, 0), (C, C, 1), 180)
    assert overlap(pin, reversed_base) < 1e-5
    assert overlap(reversed_base, pin.translate((0, 0, 2))) > 1

    def withdraw(mm):
        return pin.translate((mm / sqrt(2), mm / sqrt(2), 0))

    for retreat in (0, 0.15, 0.3):
        assert sum(overlap(q, withdraw(retreat)) for q in (leg, base)) < 1e-5
    assert sum(overlap(q, withdraw(0.50)) for q in (leg, base)) > 1e-5
    assert sum(overlap(q, withdraw(5)) for q in (leg, base)) > 0.01
    assert overlap(leg, withdraw(-0.2)) > 0.01
    # Kinematic envelope, with nominal rigid rotation about each finger root.
    # This estimates travel and free room, not material response or force.
    neutral = lock_pin().translate((0, 0, -PIN / 2))
    front = neutral.intersect(
        cq.Workplane("XY").box(32, 15, 8).translate((FLEX_ROOT - 16, 0, 0))
    )
    fingers = []
    for side in (-1, 1):
        mask = (
            cq.Workplane("XY").box(32, 9, 8).translate((FLEX_ROOT + 16, side * 4.5, 0))
        )
        arm = neutral.intersect(mask).rotate(
            (FLEX_ROOT, side * 1.6, 0), (FLEX_ROOT, side * 1.6, 1), -side * 1.65
        )
        fingers.append(arm)
    assert overlap(*fingers) < 1e-5
    compressed = pin_frame(front.union(fingers[0]).union(fingers[1]))
    for withdrawal in (0, 1, 3, 6, 10, 16, 22, 28, 34, 40, 45):
        slide = withdrawal / sqrt(2)
        moving = compressed.translate((slide, slide, 0))
        assert sum(overlap(q, moving) for q in (leg, base)) < 1e-5, withdrawal
    # Deliberately oversize a single scrap section in CAD only.
    assert overlap(leg, r8.box(SOCKET + 0.4, 18, 0.5, BASE_Z + 18)) > 0.001
    assert isclose(base.val().BoundingBox().zmax, BASE_Z + ENGAGE, abs_tol=1e-5)
    assert isclose(top.val().BoundingBox().zmax, 209.5, abs_tol=1e-5)
    for angle in (0, 90):
        card = r8.prior.box(
            SLOT_DEPTH - 0.4,
            SLOT - 0.1,
            179,
            (C + POST / 2 - (SLOT_DEPTH - 0.4) / 2, C, BASE_Z + 0.5),
        )
        assert overlap(leg, card.rotate((C, C, 0), (C, C, 1), angle)) < 1e-5
    step = cq.importers.importStep(str(OUT / "tote-topper-210-assembly.step"))
    assert len(step.solids().vals()) == 5 and step.val().isValid()
    assert isclose(volume(step), sum(volume(p) for p in a.values()), rel_tol=1e-6)
    parts = print_parts(a)
    parts["01B-post-mini-diagonal"] = parts["01-post-side"].rotate(
        (0, 0, 0), (0, 0, 1), 45
    )
    meshes(parts)
    print(json.dumps(bearing, indent=2), flush=True)
    (OUT / "assembly-checks.json").write_text(
        json.dumps(
            {
                "fit_mm_per_face": vars(fit),
                "perturbation_test_mm_per_face": vars(altered),
                "seat_contact_probe_0.01mm": bearing,
                "pairwise_intersections_tested": 10,
                "rim_seat_mm": 210,
                "free_pin_verified_seated_and_backed_out_mm": [0, 0.15, 0.3],
                "printed_fit_and_cycle_life": "untested",
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
