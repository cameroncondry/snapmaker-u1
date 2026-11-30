"""Verify the two fit kits and the complete coaxial push-out path in revision 11 housings."""

import json
from itertools import combinations
from math import isclose
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import numpy as np
import trimesh
import cadquery as cq
from parts import (
    OUT,
    WORK,
    NOSE,
    REACH,
    STROKE,
    TOP_BEVEL,
    BOTTOM_BEVEL,
    r11,
    r10,
    cad,
    top_key,
    bottom_key,
    pin,
    pusher,
)
from importlib.util import module_from_spec, spec_from_file_location

spec = spec_from_file_location("fit_probes", r11.BASE / "check.py")
probe = module_from_spec(spec)
spec.loader.exec_module(probe)


def check_packages():
    files = sorted(OUT.glob("*/*.stl"))
    assert len(files) == len(list(OUT.glob("*/*.3mf"))) == 7
    for file in files:
        mesh = trimesh.load_mesh(file)
        assert (
            mesh.is_volume and len(mesh.split()) == 1 and abs(mesh.bounds[0, 2]) < 0.001
        )
        cadpart = cq.importers.importStep(str(WORK / "steps" / (file.stem + ".step")))
        box = cadpart.val().BoundingBox()
        assert np.allclose(mesh.extents, [box.xlen, box.ylen, box.zlen], atol=0.04)
        assert isclose(mesh.volume, probe.volume(cadpart), rel_tol=0.0002)
        with ZipFile(file.with_suffix(".3mf")) as pkg:
            model = ET.fromstring(pkg.read("3D/3dmodel.model"))
        assert (
            model.get("unit") == "millimeter" and len(model.findall(".//{*}item")) == 1
        )
        vertices = np.array(
            [[float(v.get(a)) for a in "xyz"] for v in model.findall(".//{*}vertex")]
        )
        faces = np.array(
            [
                [int(f.get(a)) for a in ("v1", "v2", "v3")]
                for f in model.findall(".//{*}triangle")
            ]
        )
        assert np.array_equal(mesh.faces, faces) and np.allclose(
            vertices - vertices.min(axis=0), mesh.vertices - mesh.bounds[0]
        )
        if "key-" in file.stem:
            width = 24.5 if "0p00" in file.stem else 24.3
            bevel = TOP_BEVEL if "top-key" in file.stem else BOTTOM_BEVEL
            height = mesh.extents[2]
            for z in (0.05, bevel + 0.1, height - bevel - 0.1, height - 0.05):
                section = mesh.section(plane_origin=(0, 0, z), plane_normal=(0, 0, 1))
                expected = width - 2 * max(0, bevel - min(z, height - z))
                assert np.allclose(
                    np.ptp(section.vertices[:, :2], axis=0), expected, atol=0.001
                )


def push_envelope(tool):
    # Sweep two conservative boxes through approach and the full working stroke;
    # each contains its portion of the tool for every intermediate position.
    tip = 19.95
    furthest = tip + 5.0

    def sweep(start, end, width, thickness):
        return (
            cq.Workplane("XY")
            .box(end - start, width, thickness)
            .translate(((start + end) / 2, 0, 0))
        )

    box = tool.val().BoundingBox()
    return sweep(tip - STROKE, furthest + REACH, NOSE, NOSE).union(
        sweep(tip - STROKE + REACH, furthest + box.xmax, box.ylen, NOSE)
    )


def tip_contact(fitted, tool):
    # Section 0.01 mm into the end faces to measure contact on each fork tip.
    contact = tool.translate((19.95 - 0.01, 0, -NOSE / 2)).intersect(fitted)
    areas = []
    for sign in (-1, 1):
        half = cq.Workplane("XY").box(100, 10, 10).translate((0, 5 * sign, 0))
        areas.append(probe.overlap(contact, half) / 0.01)
    assert min(areas) > 3.0 and abs(areas[0] - areas[1]) < 0.001
    return [round(a, 2) for a in areas]


def main():
    check_packages()
    post = r11.leg()
    tool = pusher()
    swept = push_envelope(tool)
    results = {}
    for label, gap in r10.FITS.items():
        parts = r11.assembly(post, gap)
        top = top_key(gap).translate((0, 0, r11.KEY_FLOOR))
        bottom = bottom_key(gap)
        parts.update(upper_key=top, bottom_key=bottom)
        fitted = pin(gap).translate((0, 0, -r10.SHAFT_BORE / 2 + gap))
        old = r10.pin(gap).translate((0, 0, -r10.SHAFT_BORE / 2 + gap))
        assert probe.volume(fitted.cut(old)) < 1e-5
        # Test the edited spring shape with the established compression proxy.
        probe.pin = pin
        stations = (
            ("foot_pin", r10.FOOT_PIN_Z, parts["foot"], bottom),
            ("leg_pin", r10.LEG_PIN_Z, post, bottom),
            ("top_pin", r11.PIN_Z, post, top),
        )
        for name, z, housing, insert in stations:
            parts[name] = r10.at_pin(fitted, z)
            probe.check_pin(housing, insert, parts[name], z, gap)
            path = r10.at_pin(swept, z)
            assert path.val().BoundingBox().zmin > 0
            for stationary in (parts["plate"], post, parts["foot"], top, bottom):
                assert probe.overlap(path, stationary) < 1e-5, (label, name)
            # At full stroke the head is exposed and the pin clears the key throat.
            released = r10.at_pin(fitted.translate((-STROKE, 0, 0)), z)
            # The opposite housing guide re-compresses the barbs during final removal.
            # Check that full stroke clears the controlling center throat of the key.
            assert probe.overlap(released, insert) < 1e-5, (
                label,
                name,
                probe.overlap(released, insert),
            )
            compressed = r10.at_pin(
                probe.compressed_pin(gap).translate((-STROKE, 0, 0)), z
            )
            assert (
                probe.overlap(compressed, housing) + probe.overlap(compressed, insert)
                < 1e-5
            )
        for a, b in combinations(parts.values(), 2):
            assert probe.overlap(a, b) < 1e-5
        for key, z in ((top, r11.PIN_Z), (bottom, (r10.KEY_TOP + r10.KEY_BOTTOM) / 2)):
            assert probe.volume(key.cut(probe.flip(key, z))) < 1e-5
        probe.flat_gap(parts["plate"], top, r11.TOP + 2, gap, True)
        probe.flat_gap(post, top, r11.TOP - 2, gap)
        probe.flat_gap(parts["foot"], bottom, 9, gap)
        probe.flat_gap(post, bottom, 45, gap)
        results[label] = dict(
            assembled_pairs=28,
            pin_locations=3,
            continuous_pusher_stroke_mm=STROKE,
            relaxed_tip_contact_mm2=tip_contact(fitted, tool),
            legacy_tip_contact_mm2=tip_contact(old, tool),
            key_reversal=True,
            printed_release_force="unmeasured",
        )
    (OUT / "fit-checks.json").write_text(json.dumps(results, indent=2) + "\n")
    print(results)


if __name__ == "__main__":
    main()
