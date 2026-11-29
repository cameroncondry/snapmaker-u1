"""Check assembled and reversed keys, unmodified lower joint and exported print geometry."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from math import isclose
import json
import cadquery as cq
import trimesh
import numpy as np
from joint import (
    BASE,
    OUT,
    WORK,
    TOP,
    KEY_FLOOR,
    PIN_Z,
    KEY_HEIGHT,
    cad,
    r10,
    leg,
    assembly,
)

# Older revisions also have a check.py on the CAD import path.
probe_module = spec_from_file_location("revision_10_probes", BASE / "check.py")
checks = module_from_spec(probe_module)
probe_module.loader.exec_module(checks)


def verify():
    post = leg()
    old_post = r10.leg()
    lower_region = cad.r8.box(60, 60, KEY_FLOOR - r10.SEAT, r10.SEAT)
    assert checks.volume(old_post.intersect(lower_region).cut(post)) < 1e-5
    assert checks.volume(post.cut(old_post)) < 1e-5
    # Even the uppermost part of the new pin notch is below the bearing shoulder.
    shoulder_roof = TOP - r10.housing_bore(PIN_Z).val().BoundingBox().zmax
    assert shoulder_roof >= 1.5
    results = {}
    for label, gap in r10.FITS.items():
        parts = assembly(post, gap)
        plate, foot, insert, top, pin = [
            parts[k] for k in ("plate", "foot", "bottom_key", "upper_key", "top_pin")
        ]
        pairs = list(combinations(parts.values(), 2))
        assert len(pairs) == 28 and all(checks.overlap(a, b) < 1e-5 for a, b in pairs)
        plate_region = cad.r8.box(40, 40, 6, TOP)
        old_top = r10.top_key(gap).translate((0, 0, TOP - cad.UPPER_DEPTH))
        working_end = top.intersect(plate_region)
        assert (
            checks.volume(working_end.cut(old_top))
            + checks.volume(old_top.intersect(plate_region).cut(top))
            < 1e-5
        )
        for orientation in (top, checks.flip(top, PIN_Z)):
            assert checks.volume(orientation.cut(top)) < 1e-5
            checks.flat_gap(plate, orientation, TOP + 2, gap, True)
            checks.flat_gap(post, orientation, TOP - 2, gap)
            checks.check_pin(post, orientation, pin, PIN_Z, gap)
            for lift in (0, 0.1, 2, 5, 15, 24):
                assert checks.overlap(plate.translate((0, 0, lift)), orientation) < 1e-5
                assert checks.overlap(plate.translate((0, 0, lift)), pin) < 1e-5
                assert checks.overlap(post, orientation.translate((0, 0, lift))) < 1e-5
        for housing, z, name in (
            (foot, r10.FOOT_PIN_Z, "foot_pin"),
            (post, r10.LEG_PIN_Z, "leg_pin"),
        ):
            checks.check_pin(housing, insert, parts[name], z, gap)
        checks.flat_gap(foot, insert, 9, gap)
        checks.flat_gap(post, insert, 45, gap)
        # Verify positive shoulder and floor contact independently of pin engagement.
        bearing = checks.overlap(post, plate.translate((0, 0, -0.01))) / 0.01
        bottom_seat = checks.overlap(post, top.translate((0, 0, -0.01))) / 0.01
        assert bearing > 590 and bottom_seat > 500
        kit = OUT / ("fit-" + label)
        step = cq.importers.importStep(str(kit / f"tote-topper-{label}.step"))
        assert step.val().isValid() and len(step.solids().vals()) == 8
        assert isclose(
            checks.volume(step), sum(map(checks.volume, parts.values())), rel_tol=1e-6
        )
        for axis in "xyz":
            for edge in ("min", "max"):
                attr = axis + edge
                expected = (min if edge == "min" else max)(
                    getattr(p.val().BoundingBox(), attr) for p in parts.values()
                )
                assert abs(getattr(step.val().BoundingBox(), attr) - expected) < 0.001
        for name, old in (("bottom-key", "bottom-key"), ("pin", "pin-print-two")):
            for ext in ("3mf", "stl"):
                assert (kit / f"{name}-{label}.{ext}").read_bytes() == (
                    BASE / kit.name / f"{old}-{label}.{ext}"
                ).read_bytes()
        results[label] = dict(
            assembled_solids=8,
            interference_free_pairs=len(pairs),
            upper_key_length_mm=KEY_HEIGHT,
            plate_engagement_mm=round(working_end.val().BoundingBox().zlen, 4),
            pin_axis_below_shoulder_mm=TOP - PIN_Z,
            minimum_axial_cover_over_cutter_mm=round(shoulder_roof, 3),
            shoulder_bearing_mm2=round(bearing, 2),
            upper_key_floor_contact_mm2=round(bottom_seat, 2),
            reversed_key_and_pin_pass=True,
        )
    for stem in ("foot", "lower-leg-coupon", "01-corner-fit-saddle"):
        for ext in ("3mf", "stl"):
            f = f"{stem}.{ext}"
            assert (OUT / "common" / f).read_bytes() == (
                BASE / "common" / f
            ).read_bytes()
    checks.OUT = OUT
    checks.packages()
    for path in (WORK / "steps").glob("*.step"):
        source = cq.importers.importStep(str(path))
        box = source.val().BoundingBox()
        (stl,) = OUT.glob("*/" + path.stem + ".stl")
        mesh = trimesh.load_mesh(stl)
        assert np.allclose(mesh.extents, [box.xlen, box.ylen, box.zlen], atol=0.04)
        assert isclose(mesh.volume, checks.volume(source), rel_tol=2e-4)
    for f in (OUT / "common").glob("leg*.stl"):
        mesh = trimesh.load_mesh(f)
        assert np.max(mesh.extents[:2]) <= 180.001
    (OUT / "fit-checks.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    verify()
