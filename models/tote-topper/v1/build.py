"""Rebuild V1 from local source and compare against the frozen release meshes."""

import argparse
import hashlib
import json
from pathlib import Path
import cadquery as cq
import numpy as np
import trimesh
import parts
import placement
import receivers
import rim
import upper

HERE = Path(__file__).resolve().parent


def build(dest):
    post = upper.leg()
    side = placement.as_printed_side(post)
    foot = receivers.foot()
    plate = rim.saddle()
    items = [
        ("common", n, p)
        for n, p in [
            ("01-corner-fit-saddle", plate),
            ("foot", foot),
            ("leg-side", side),
            ("leg-mini-diagonal", side.rotate((0, 0, 0), (0, 0, 1), 45)),
            ("upper-leg-coupon", placement.as_printed_side(upper.upper_coupon(post))),
            (
                "lower-leg-coupon",
                placement.as_printed_side(
                    post.intersect(placement.box(50, 50, 31, receivers.SEAT))
                ),
            ),
        ]
    ]
    for group, name, part in [*items, *parts.printable()]:
        folder = dest / group
        folder.mkdir(exist_ok=True, parents=True)
        rim.export(folder, name, part)
    for label, gap in receivers.FITS.items():
        assy = cq.Assembly(name="Tote Topper V1 " + label)
        for name, part in [
            ("plate", plate.translate((0, 0, upper.TOP))),
            ("leg", post),
            ("foot", foot),
            ("top_key", parts.top_key(gap).translate((0, 0, upper.KEY_FLOOR))),
            ("bottom_key", parts.bottom_key(gap)),
        ]:
            assy.add(part, name=name)
        for name, z in [
            ("foot_pin", receivers.FOOT_PIN_Z),
            ("leg_pin", receivers.LEG_PIN_Z),
            ("upper_pin", upper.PIN_Z),
        ]:
            assy.add(
                receivers.at_pin(
                    parts.pin(gap).translate((0, 0, -receivers.SHAFT_BORE / 2 + gap)), z
                ),
                name=name,
            )
        file = dest / ("fit-" + label) / ("assembly-" + label + ".step")
        assy.export(str(file))
        assert len(cq.importers.importStep(str(file)).solids().vals()) == 8


def check(dest):
    for rel, digest in json.loads((HERE / "baseline.json").read_text()).items():
        reference = HERE / rel
        assert hashlib.sha256(reference.read_bytes()).hexdigest() == digest, rel
        if reference.suffix == ".stl":
            a, b = (trimesh.load_mesh(p) for p in (reference, dest / rel))
            assert a.is_volume and b.is_volume and np.allclose(a.bounds, b.bounds)
            from scipy.spatial import cKDTree

            for first, second in ((a, b), (b, a)):
                assert (
                    cKDTree(second.vertices).query(first.vertices)[0].max() < 0.001
                ), rel
            assert abs(a.volume - b.volume) < 0.01, rel


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument(
        "destination",
        type=Path,
        help="separate output folder for the generated package",
    )
    dest = cli.parse_args().destination.resolve()
    if dest == HERE:
        cli.error(
            "Choose a separate destination to preserve the frozen print-file hashes."
        )
    build(dest)
    check(dest)
