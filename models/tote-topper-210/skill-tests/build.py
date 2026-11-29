"""Export complete one-leg kits and validate their interfaces in assembled coordinates."""

from itertools import combinations
import json
import math
import shutil
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

from common import BASELINE, HERE, WORK, r8

sys.path.insert(0, str(HERE / "02-flowful"))
from detent import pin

sys.path.insert(0, str(WORK / "cad-skill"))
from mating import check_mating

NAMES = {
    "post": "03A-post-side-U1",
    "base": "03B-base-upright",
    "pin": "03C-lock-pin",
    "locator": "03D-plate-locator-upright",
}
LOWER = "02B-lower-post-and-card-coupon-side"
PEG = "02C-base-peg-coupon-upright"
UPPER = "02A-upper-post-coupon-side"


def volume(obj):
    return sum(s.Volume() for s in obj.solids().vals())


def overlap(a, b):
    return volume(a.intersect(b))


def archive_part(folder, name):
    for ext in (".stl", ".3mf"):
        shutil.copyfile(BASELINE / (name + ext), folder / (name + ext))


def dry_model(folder):
    parts = r8.assembly_parts()
    changed = {}
    if folder.name.startswith("01"):
        parts["base"] = cq.importers.importStep(str(WORK / "trilly-foot.step"))
        changed[NAMES["base"]] = parts["base"]
    elif folder.name.startswith("02"):
        flat = pin()
        parts["pin"] = r8.pin_pose(
            flat.translate((0, 0, -2)).rotate((0, 0, 0), (1, 0, 0), 45)
        )
        changed[NAMES["pin"]] = flat
    else:
        for k in ("base", "post"):
            parts[k] = cq.importers.importStep(str(WORK / f"khana-{k}.step"))
        changed[NAMES["base"]] = parts["base"]
        changed[NAMES["post"]] = r8.as_printed_side(parts["post"])
        changed[LOWER] = r8.as_printed_side(
            parts["post"].intersect(r8.box(50, 50, 32, 25))
        )
        changed[PEG] = (
            parts["base"].intersect(r8.box(56, 56, 31, 20)).translate((0, 0, -20))
        )
    for name in [*NAMES.values(), LOWER, PEG, UPPER, "01-corner-fit-saddle"]:
        if name in changed:
            r8.prior.OUT = folder
            r8.prior.export(name, changed[name], (270, 270, 270))
        else:
            archive_part(folder, name)
    return parts, changed


def verify(folder, parts, changed):
    for (a, p), (b, q) in combinations(parts.items(), 2):
        assert overlap(p, q) < 1e-5, (a, b)
    post, base, plate, locator, lock = [
        parts[n] for n in ("post", "base", "plate", "locator", "pin")
    ]
    for rise in (0, 0.1, 1, 5, 14, 20, 24, 25):
        assert overlap(base, post.translate((0, 0, rise))) < 1e-5
    assert math.isclose(plate.val().BoundingBox().zmin + 5, 210, abs_tol=1e-5)
    for k in ("base", "post"):
        assert parts[k].val().isValid() and len(parts[k].solids().vals()) == 1
    bearings = [
        overlap(base, post.translate((0, 0, -0.01))) / 0.01,
        overlap(post, plate.translate((0, 0, -0.01))) / 0.01,
    ]
    assert min(bearings) > 1000
    # Isolate the peg from the shoulder for directional play probes.
    peg = base.intersect(r8.box(32, 32, 28, 25.01))
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        for step, hit in [(0.099, False), (0.101, True)]:
            assert (
                overlap(post, peg.translate((dx * step, dy * step, 0))) > 1e-5
            ) == hit
    assert overlap(lock, post.translate((0, 0, 3))) > 1
    assert overlap(lock.translate((0, 0, 3)), base) > 1
    pin_path = []
    for travel in range(-64, 1):
        d = travel / math.sqrt(2)
        shifted = lock.translate((d, d, 0))
        pin_path.append(overlap(shifted, post) + overlap(shifted, base))
    if folder.name.startswith("03"):
        assert math.isclose(peg.val().BoundingBox().zmax, 49, abs_tol=1e-4)
        # Probe inside both flats near the top of the extended section.
        for z, clear in [(49.46, True), (49.52, False)]:
            probe = r8.box(23.9, 23.9, 0.01, z)
            assert (overlap(post, probe) < 1e-5) == clear
    if folder.name.startswith("02"):
        # Maximum compressed head envelope that the shaft must pass through.
        # This is a kinematic feasibility check, not a prediction of PETG force.
        flat = pin()
        for sign in (-1, 1):
            cutter = (
                cq.Workplane("XY").box(12, 8, 8).translate((31, sign * (2.04 + 4), 2))
            )
            flat = flat.cut(cutter)
        compressed = r8.pin_pose(
            flat.translate((0, 0, -2)).rotate((0, 0, 0), (1, 0, 0), 45)
        )
        for travel in range(-64, 1):
            d = travel / math.sqrt(2)
            trial = compressed.translate((d, d, 0))
            assert overlap(trial, base) + overlap(trial, post) < 1e-5
        check_mating(post, peg, clearance=0.10)
        check_mating(post, locator, clearance=0.10)
        assert max(pin_path) > 0.1 and pin_path[-1] < 1e-5
    else:
        assert max(pin_path) < 1e-5
    for axis in (0, 90):
        for width, hit in [(3.49, False), (3.55, True)]:
            card = r8.prior.box(7, width, 180, (r8.CENTER + 19.52, r8.CENTER, 25))
            card = card.rotate(r8.CENTER_ORIGIN, (r8.CENTER, r8.CENTER, 1), axis)
            assert (overlap(post, card) > 1e-5) == hit
    for ext in (".stl", ".3mf"):
        platefile = "01-corner-fit-saddle" + ext
        assert (folder / platefile).read_bytes() == (BASELINE / platefile).read_bytes()
    for name, part in changed.items():
        mesh = trimesh.load_mesh(folder / (name + ".stl"))
        assert (
            len(mesh.split()) == 1 and mesh.is_volume and abs(mesh.bounds[0, 2]) < 1e-4
        )
        with ZipFile(folder / (name + ".3mf")) as package:
            xml = ET.fromstring(package.read("3D/3dmodel.model"))
        verts = [
            [float(v.attrib[k]) for k in "xyz"]
            for v in xml.iter()
            if v.tag.endswith("}vertex")
        ]
        faces = [
            [int(v.attrib[k]) for k in ("v1", "v2", "v3")]
            for v in xml.iter()
            if v.tag.endswith("}triangle")
        ]
        offset = [10 - mesh.bounds[0, 0], 10 - mesh.bounds[0, 1], 0]
        assert np.allclose(
            mesh.vertices + offset, verts, atol=1e-5, rtol=0
        ) and np.array_equal(mesh.faces, faces)
        assert math.isclose(mesh.volume, volume(part), rel_tol=1e-4)
    assembly = cq.Assembly(name="Topper")
    for name, p in parts.items():
        assembly.add(p, name=name)
    step = folder / "assembly.step"
    assembly.export(str(step))
    restored = cq.importers.importStep(str(step))
    assert len(restored.solids().vals()) == 5
    assert math.isclose(
        volume(restored), sum(map(volume, parts.values())), rel_tol=1e-7
    )
    model = cq.Compound.makeCompound([p.val() for p in parts.values()])
    bb1 = model.BoundingBox()
    bb2 = restored.val().BoundingBox()
    assert all(
        abs(getattr(bb1, k) - getattr(bb2, k)) < 1e-4 for k in ("xlen", "ylen", "zlen")
    )
    return dict(
        bearing_mm2=[round(n, 2) for n in bearings],
        clearance_per_face_mm=0.10,
        max_rigid_pin_overlap_during_insertion_mm3=round(max(pin_path), 4),
        verified_plate_rim_height_mm=210,
        changed_exports=list(changed),
    )


def main():
    for folder in sorted(HERE.glob("0*-*")):
        parts, changed = dry_model(folder)
        results = verify(folder, parts, changed)
        (folder / "checks.json").write_text(json.dumps(results, indent=2) + "\n")
        colors = {
            "base": (0.27, 0.45, 0.41),
            "post": (0.34, 0.51, 0.48),
            "plate": (0.84, 0.42, 0.26),
            "locator": (0.88, 0.71, 0.44),
            "pin": (0.87, 0.68, 0.35),
        }
        r8.render_scene(
            [(p, colors[n]) for n, p in parts.items()],
            folder / "assembly.png",
            focus=(27, 27, 110),
            scale=3.15,
        )
        joint = parts["post"].intersect(r8.box(50, 50, 32, 25)).translate((0, 0, 34))
        r8.render_scene(
            [
                (parts["base"], colors["base"]),
                (joint, colors["post"]),
                (parts["pin"].translate((-25, -25, 0)), colors["pin"]),
            ],
            folder / "joint.png",
            focus=(27, 27, 41),
            scale=5.1,
        )
        print(folder.name, results, flush=True)


if __name__ == "__main__":
    main()
