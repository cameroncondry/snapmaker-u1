"""Inspect the delivered layouts directly. Optionally check previously sliced G-code."""

import argparse
import json
import re
from itertools import combinations
from math import ceil, sqrt
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from projects import OUT


def meta(node, key):
    return node.find(f"metadata[@key='{key}']").get("value")


def mesh_signature(mesh):
    vertices = [
        tuple(float(v.get(k)) for k in "xyz") for v in mesh.findall(".//{*}vertex")
    ]
    origin = vertices[0]
    offsets = [tuple(round(x - o, 6) for x, o in zip(v, origin)) for v in vertices]
    faces = [
        tuple(int(t.get(k)) for k in ("v1", "v2", "v3"))
        for t in mesh.findall(".//{*}triangle")
    ]
    return offsets, faces


def check(printer, gcode_dir=None, baseline=None):
    mini = printer == "mini"
    label = "A1 Mini" if mini else "U1"
    side = 180 if mini else 270
    suffix = "-mini" if mini else ""
    expected = {
        "Starter kit - pin fits and cardboard": [
            "pin-perfect",
            "pin-snug",
            "pin-loose",
            "key-snug",
            "gauge-cardboard",
            "pin-pusher",
        ],
        "Top plate": ["plate"],
        "Vent foot": ["foot-vent"],
        "Low foot - 2.75 mm board": ["foot-low-board-2p75"],
        "Low foot - 1.75 mm board": ["foot-low-board-1p75"],
        "One corner - Perfect hardware": ["key-snug"] * 2 + ["pin-perfect"] * 4,
        "One corner - Snug hardware": ["key-snug"] * 2 + ["pin-snug"] * 4,
        "One corner - Loose hardware": ["key-loose"] * 2 + ["pin-loose"] * 4,
        "Leg - 2.75 mm board": ["leg-board-2p75" + suffix],
        "Leg - 1.75 mm board": ["leg-board-1p75" + suffix],
        "Pin width test": [
            "pin-width-perfect-000",
            "pin-width-snug-010",
            "pin-width-loose-020",
        ],
    }
    expected["Pin interference and bump test"] = [
        "pin-test-1-interference-010",
        "pin-test-2-interference-020",
        "pin-test-3-snug-bump-150",
        "pin-test-4-snug-bump-200",
    ]
    expected["Perfect pin confirmation"] = ["pin-perfect"]
    with ZipFile(OUT / f"Tote Topper V2 - {label}.3mf") as package:
        assert package.testzip() is None
        raw_settings = package.read("Metadata/project_settings.config")
        settings = json.loads(raw_settings)
        config = ET.fromstring(package.read("Metadata/model_settings.config"))
        model = ET.fromstring(package.read("3D/3dmodel.model"))
    assert settings["printer_model"] == (
        "Bambu Lab A1 mini" if mini else "Snapmaker U1"
    )
    assert list(map(float, settings["nozzle_diameter"])) == (
        [0.2] if mini else [0.4] * 4
    )
    assert settings["print_settings_id"] and any(settings["filament_settings_id"])
    assert settings["fill_multiline"] == "1"
    if baseline:
        with ZipFile(baseline) as saved:
            prepared = saved.read("Metadata/project_settings.config")
            if mini:
                assert settings == (json.loads(prepared) | {"fill_multiline": "1"})
            else:
                assert raw_settings == prepared
            old_plates = ET.fromstring(
                saved.read("Metadata/model_settings.config")
            ).findall("plate")
        for k in ("locked", "filament_map_mode", "filament_maps"):

            def values(plates):
                return {
                    el.get("value")
                    for p in plates
                    for el in p.findall(f"metadata[@key='{k}']")
                }

            assert values(config.findall("plate")) == values(old_plates)
    assert model.get("unit") == "millimeter"
    objects = {o.get("id"): o for o in config.findall("object")}
    assert all(meta(o, "extruder") == "1" for o in objects.values())
    resources = {o.get("id"): o for o in model.findall(".//{*}resources/{*}object")}
    items = {o.get("objectid"): o for o in model.findall(".//{*}build/{*}item")}
    heights = json.loads((OUT / "validation/mesh-checks.json").read_text())
    plates = config.findall("plate")
    assert [meta(p, "plater_name") for p in plates] == list(expected)
    assert all(item.get("printable") == "1" for item in items.values())
    references = {}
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
            if name not in references:
                with ZipFile(OUT / "parts" / (name + ".3mf")) as neutral:
                    source = ET.fromstring(neutral.read("3D/3dmodel.model"))
                    references[name] = mesh_signature(source.find(".//{*}mesh"))
            assert mesh_signature(mesh) == references[name], (
                title,
                name,
                "mesh mismatch",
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
        record = {
            "objects": names,
            "all_objects_tool": 1,
            "layout_verified": True,
            "part_meshes_verified": True,
        }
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
    parser.add_argument("--mini-baseline", type=Path)
    parser.add_argument("--u1-baseline", type=Path)
    args = parser.parse_args()
    result = dict(
        check(p, d, args.mini_baseline if p == "mini" else args.u1_baseline)
        for p, d in (("mini", args.mini_gcode), ("u1", args.u1_gcode))
    )
    (OUT / "validation/project-checks.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
