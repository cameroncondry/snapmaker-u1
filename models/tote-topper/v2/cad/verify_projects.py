"""Inspect the delivered layouts directly. Optionally check previously sliced G-code."""

import argparse
import json
import re
from itertools import combinations
from math import ceil, sqrt
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from projects import OUT, dry_slice


def meta(node, key):
    return node.find(f"metadata[@key='{key}']").get("value")


def check(printer, gcode_dir=None):
    mini = printer == "mini"
    label = "A1 Mini" if mini else "U1"
    side = 180 if mini else 270
    suffix = "-mini" if mini else ""
    trials = ["pin-perfect", "pin-interference-005", "pin-interference-010"]
    expected = {
        "Pin experiment and cardboard fit": trials + ["gauge-cardboard"],
        "Key, pin fits and pusher": ["pin-loose", "pin-snug", "pin-snug-095"]
        + trials
        + ["key-snug", "pin-pusher"],
        "Top plate": ["plate"],
        "Vent foot": ["foot-vent"],
        "Low foot - 2.75 mm board": ["foot-low-board-2p75"],
        "Low foot - 1.75 mm board": ["foot-low-board-1p75"],
        "One corner - Snug hardware": ["key-snug"] * 2 + ["pin-snug"] * 4,
        "One corner - Loose hardware": ["key-loose"] * 2 + ["pin-loose"] * 4,
        "Leg - 2.75 mm board": ["leg-board-2p75" + suffix],
        "Leg - 1.75 mm board": ["leg-board-1p75" + suffix],
    }
    with ZipFile(OUT / f"Tote Topper V2 - {label}.3mf") as package:
        assert package.testzip() is None
        settings = json.loads(package.read("Metadata/project_settings.config"))
        config = ET.fromstring(package.read("Metadata/model_settings.config"))
        model = ET.fromstring(package.read("3D/3dmodel.model"))
    assert settings.keys() <= {
        "printer_settings_id",
        "printer_model",
        "printer_variant",
        "nozzle_diameter",
        "printable_area",
        "printable_height",
        "bed_exclude_area",
        "print_settings_id",
        "filament_settings_id",
    }
    assert (
        settings["printer_settings_id"] == (dry_slice.MINI if mini else dry_slice.U1)[2]
    )
    assert settings["print_settings_id"] == "" and settings["filament_settings_id"] == [
        ""
    ]
    assert model.get("unit") == "millimeter"
    objects = {o.get("id"): o for o in config.findall("object")}
    resources = {o.get("id"): o for o in model.findall(".//{*}resources/{*}object")}
    items = {o.get("objectid"): o for o in model.findall(".//{*}build/{*}item")}
    heights = json.loads((OUT / "validation/mesh-checks.json").read_text())
    plates = config.findall("plate")
    assert [meta(p, "plater_name") for p in plates] == list(expected)
    used = []
    result = {}
    for i, plate in enumerate(plates):
        assert int(meta(plate, "plater_id")) == i + 1
        title = meta(plate, "plater_name")
        ids = [meta(inst, "object_id") for inst in plate.findall("model_instance")]
        used.extend(ids)
        names = [meta(objects[k], "name") for k in ids]
        assert names == expected[title]
        cols = ceil(sqrt(len(plates)))
        ox, oy = (i % cols) * side * 1.2, -(i // cols) * side * 1.2
        boxes = []
        for k, name in zip(ids, names):
            wrapper = resources[k]
            mesh = resources[wrapper.find(".//{*}component").get("objectid")].find(
                "{*}mesh"
            )
            vertices = [
                tuple(float(v.get(c)) for c in "xyz")
                for v in mesh.findall(".//{*}vertex")
            ]
            transform = list(map(float, items[k].get("transform").split()))
            assert transform[:9] == [1, 0, 0, 0, 1, 0, 0, 0, 1]
            x, y, z = transform[9:]
            xs, ys, zs = zip(*vertices)
            size = heights["parts/" + name]["size_mm"]
            assert all(
                abs(max(v) - min(v) - extent) < 0.001
                for v, extent in zip((xs, ys, zs), size)
            )
            assert abs(min(zs) + z) < 0.001
            brim = (
                float(meta(objects[k], "brim_width")) if name.startswith("leg-") else 0
            )
            assert brim == (5 if name.startswith("leg-") else 0)
            rect = (
                min(xs) + x - ox - brim,
                min(ys) + y - oy - brim,
                max(xs) + x - ox + brim,
                max(ys) + y - oy + brim,
            )
            assert min(rect) > 0 and max(rect) < side
            boxes.append(rect)
        assert all(
            a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1]
            for a, b in combinations(boxes, 2)
        )
        record = {"objects": names, "layout_verified": True}
        gcode = gcode_dir / f"plate_{i+1}.gcode" if gcode_dir else None
        if gcode and gcode.is_file():
            data = gcode.read_text()
            h = float(re.search(r"max_z_height: ([\d.]+)", data)[1])
            sizes = [heights["parts/" + n]["size_mm"][2] for n in names]
            assert abs(h - max(sizes)) < 0.15
            if mini:
                values = (
                    re.search(r"; object max height: (.+)", data)[1].strip().split(",")
                )
                assert len(values) == len(names) and all(
                    abs(a - b) < 0.15
                    for a, b in zip(sorted(map(float, values)), sorted(sizes))
                )
            else:
                emitted = set(
                    re.findall(
                        r"^; printing object (.*?) id:(\d+) copy (\d+)", data, re.M
                    )
                )
                assert sorted(n for n, _, _ in emitted) == sorted(names)
            types = set(re.findall(r"^;\s*(?:FEATURE|TYPE):\s*([^\n]+)", data, re.M))
            assert not any(t.lower().startswith("support") for t in types)
            if any(n.startswith("leg-") for n in names):
                assert any("brim" in t.lower() for t in types)
            record["sliced_height_mm"] = h
        result[title] = record
    assert sorted(used) == sorted(items) == sorted(objects)
    return label, result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mini-gcode", type=Path)
    parser.add_argument("--u1-gcode", type=Path)
    args = parser.parse_args()
    result = dict(
        check(p, d) for p, d in (("mini", args.mini_gcode), ("u1", args.u1_gcode))
    )
    (OUT / "validation/project-checks.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
