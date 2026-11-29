"""Verify actual mating surfaces, retention, print packages and preserved plate."""

from itertools import combinations
from math import sqrt, isclose
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import numpy as np
import trimesh
from model import (
    OUT,
    R09,
    C,
    TOP,
    SEAT,
    KEY_BOTTOM,
    KEY_TOP,
    FOOT_PIN_Z,
    LEG_PIN_Z,
    SHAFT_BORE,
    FITS,
    previous,
    at_pin,
    pin,
    assembled,
    common_parts,
    cq,
)


def volume(part):
    return sum(s.Volume() for s in part.solids().vals())


def overlap(a, b):
    return volume(a.intersect(b))


def close(a, b):
    return isclose(a, b, rel_tol=1e-7, abs_tol=1e-5)


def flip(shape, z):
    return shape.rotate((C, C, z), (C + 1, C + 1, z), 180)


def flat_gap(housing, key, z, gap, diagonals=False):
    sliver = key.intersect(previous.r8.box(35, 35, 0.3, z))
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if diagonals:
        dirs.extend((x / sqrt(2), y / sqrt(2)) for x in (-1, 1) for y in (-1, 1))
    for x, y in dirs:
        for d, hit in ((max(0, gap - 0.002), False), (gap + 0.002, True)):
            assert (
                overlap(housing, sliver.translate((x * d, y * d, 0))) > 1e-6
            ) == hit, (z, x, y, gap, d)


def bore_size(body, x, z, width):
    # Probe four faces across the rolled square throat, away from the edge breaks.
    for y, h in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for delta, hit in [(-0.003, False), (0.003, True)]:
            d = width / 2 + delta - 0.025
            probe = (
                cq.Workplane("XY").box(0.05, 0.05, 0.05).translate((x, y * d, h * d))
            )
            assert (overlap(body, at_pin(probe, z)) > 1e-7) == hit, (
                z,
                x,
                y,
                h,
                width,
                delta,
            )


def compressed_pin(gap):
    neutral = pin(gap).translate((0, 0, -SHAFT_BORE / 2 + gap))
    root = previous.FLEX_ROOT
    front = neutral.intersect(
        cq.Workplane("XY").box(32, 15, 8).translate((root - 16, 0, 0))
    )
    fingers = []
    for side in (-1, 1):
        mask = cq.Workplane("XY").box(32, 9, 8).translate((root + 16, side * 4.5, 0))
        pivot = (root, side * 1.6, 0)
        fingers.append(
            neutral.intersect(mask).rotate(pivot, (root, side * 1.6, 1), -side * 1.38)
        )
    assert overlap(*fingers) < 1e-5
    return front.union(fingers[0]).union(fingers[1])


def check_pin(housing, insert, p, z, gap):
    assert overlap(p, housing) < 1e-5 and overlap(p, insert) < 1e-5
    bore_size(housing, 18.5, z, 5.10)
    bore_size(insert, -8, z, SHAFT_BORE)

    # The flush head stops forward travel; the relaxed barbs stop withdrawal.
    def slide(shape, d):
        return shape.translate((d / sqrt(2), d / sqrt(2), 0))

    assert overlap(housing, slide(p, -0.20)) > 0.01
    assert overlap(insert, slide(p, 4)) > 0.01
    assert overlap(p, insert.translate((0, 0, 1))) > 0.1
    assert overlap(p, housing.translate((0, 0, 1))) > 0.1
    moving = at_pin(compressed_pin(gap), z)
    for travel in (0, 1, 4, 8, 12, 17, 22, 28, 34, 40, 45):
        q = slide(moving, travel)
        assert overlap(q, housing) + overlap(q, insert) < 1e-5, (z, gap, travel)


def packages():
    for file in OUT.glob("*/*.stl"):
        mesh = trimesh.load_mesh(file)
        assert (
            len(mesh.split()) == 1 and mesh.is_volume and abs(mesh.bounds[0, 2]) < 1e-4
        ), file
        with ZipFile(file.with_suffix(".3mf")) as s:
            root = ET.fromstring(s.read("3D/3dmodel.model"))
        vertices = np.array(
            [[float(v.get(k)) for k in "xyz"] for v in root.findall(".//{*}vertex")]
        )
        faces = np.array(
            [
                [int(v.get(k)) for k in ("v1", "v2", "v3")]
                for v in root.findall(".//{*}triangle")
            ]
        )
        assert np.array_equal(faces, mesh.faces) and np.allclose(
            vertices - vertices.min(axis=0), mesh.vertices - mesh.bounds[0]
        ), file
    for ext in ("stl", "3mf"):
        f = "01-corner-fit-saddle." + ext
        assert (OUT / "common" / f).read_bytes() == (R09 / f).read_bytes()


def main():
    common = common_parts()
    report = {}
    for label, gap in FITS.items():
        parts = assembled(common, gap)
        leg, base, plate = [common[k] for k in ("leg", "foot", "plate")]
        top, insert = parts["upper_key"], parts["bottom_key"]
        for (n, a), (m, b) in combinations(parts.items(), 2):
            v = overlap(a, b)
            assert v < 1e-5, (label, n, m, v)
        for k in (top, flip(top, (TOP - 15 + TOP + 4.5) / 2)):
            flat_gap(plate, k, TOP + 2, gap, True)
            flat_gap(leg, k, TOP - 5, gap)
            assert overlap(k, plate) + overlap(k, leg) < 1e-5
        for k in (insert, flip(insert, (KEY_TOP + KEY_BOTTOM) / 2)):
            flat_gap(base, k, 9, gap)
            flat_gap(leg, k, 45, gap)
            assert overlap(k, base) + overlap(k, leg) < 1e-5
            for z, name in ((FOOT_PIN_Z, "foot_pin"), (LEG_PIN_Z, "leg_pin")):
                assert overlap(k, parts[name]) < 1e-5
                assert overlap(k.translate((0, 0, 1)), parts[name]) > 0.1
        for z, body, n in ((FOOT_PIN_Z, base, "foot_pin"), (LEG_PIN_Z, leg, "leg_pin")):
            check_pin(body, insert, parts[n], z, gap)
        for t in (0, 0.5, 4, 16, 25, 44):
            assert overlap(base, insert.translate((0, 0, t))) < 1e-5
            assert overlap(leg.translate((0, 0, t)), insert) < 1e-5
            assert overlap(plate.translate((0, 0, t)), top) < 1e-5
        areas = [
            overlap(leg, plate.translate((0, 0, -0.01))) / 0.01,
            overlap(base, leg.translate((0, 0, -0.01))) / 0.01,
        ]
        assert min(areas) > 590
        # The insert locates itself against the blind foot floor before pinning.
        assert overlap(base, insert.translate((0, 0, -0.01))) / 0.01 > 380
        assert overlap(leg, insert.translate((0, 0, 0.49))) < 1e-5
        assert overlap(leg, insert.translate((0, 0, 0.51))) > 0.01
        step = cq.importers.importStep(
            str(OUT / ("fit-" + label) / f"tote-topper-{label}.step")
        )
        assert step.val().isValid() and len(step.solids().vals()) == 7
        assert isclose(
            volume(step), sum(volume(s) for s in parts.values()), rel_tol=1e-6
        )
        for filename, levels, width in (
            ("top-key", [1, 5, 15, 18.5], 24.5 - 2 * gap),
            ("bottom-key", [1, 11, 20, 37, 42], 24.5 - 2 * gap),
        ):
            mesh = trimesh.load_mesh(OUT / ("fit-" + label) / f"{filename}-{label}.stl")
            for h in levels:
                section = mesh.section(plane_origin=(0, 0, h), plane_normal=(0, 0, 1))
                assert np.allclose(
                    np.ptp(section.vertices[:, :2], axis=0), [width, width], atol=1e-4
                )
        shaft = (
            pin(gap)
            .intersect(cq.Workplane("XY").box(0.05, 12, 12).translate((-8, 0, 2.4)))
            .val()
            .BoundingBox()
        )
        assert close(shaft.ylen, SHAFT_BORE - 2 * gap) and close(
            shaft.zlen, SHAFT_BORE - 2 * gap
        )
        report[label] = dict(
            key_width_mm=24.50 - 2 * gap,
            pin_shaft_mm=SHAFT_BORE - 2 * gap,
            inner_bore_mm=SHAFT_BORE,
            housing_guide_mm=5.10,
            upper_and_lower_bearing_area_mm2=[round(a, 2) for a in areas],
            fitted_solids=7,
            interference_free_pairs=21,
            physical_pin_fit="untested",
        )
        print(label, report[label], flush=True)
    packages()
    (OUT / "fit-checks.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
