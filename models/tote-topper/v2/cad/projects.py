"""Build unsliced, named-plate projects with the installed printer profiles."""

import argparse
import os
import sys
import tempfile
from math import ceil, sqrt
from pathlib import Path
import json
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

OUT = Path(__file__).resolve().parents[1]

CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
ET.register_namespace("", CORE)


def tag(name):
    return "{" + CORE + "}" + name


def meta(node, key, value):
    ET.SubElement(node, "metadata", key=key, value=str(value))


def warn_open_mini(destination):
    """A live macOS recovery record can flag an old window before a rebuild."""
    if sys.platform != "darwin":
        return
    cache = Path(tempfile.gettempdir()) / "bamboo_model"
    for origin in cache.glob("*/*/origin.txt"):
        try:
            pid = int(origin.parent.name.split("#")[1])
            if pid <= 0 or Path(origin.read_text().strip()).resolve() != destination:
                continue
        except (IndexError, ValueError, OSError):
            continue
        try:
            os.kill(pid, 0)  # Probe process existence without sending a signal.
        except PermissionError:
            pass  # A process exists but belongs to another security context.
        except (OSError, OverflowError):
            continue
        print(
            f"Bambu Studio may still have {destination.name} open. "
            "Save any edits under a different name, or close the old window "
            "without saving. Reopen the rebuilt project to slice it.",
            file=sys.stderr,
            flush=True,
        )
        return


def project(printer, baseline_path=None):
    mini = printer == "mini"
    side = 180 if mini else 270
    label = "A1 Mini" if mini else "U1"

    def row(*names):
        return [(n, (i - (len(names) - 1) / 2) * 43, 0) for i, n in enumerate(names)]

    def hardware(key_fit, pin_fit):
        return [("key-" + key_fit, x, -17) for x in (-16, 16)] + [
            ("pin-" + pin_fit, x, y) for x in (-23, 23) for y in (8, 22)
        ]

    plates = [
        (
            "Starter kit - pin fits and cardboard",
            [
                ("pin-perfect", -43, -13),
                ("pin-snug", 0, -13),
                ("pin-loose", 43, -13),
                ("key-snug", -45, 14),
                ("gauge-cardboard", -10, 14),
                ("pin-pusher", 34, 14),
            ],
        ),
        ("Top plate", row("plate")),
        ("Vent foot", row("foot-vent")),
        ("Low foot - 2.75 mm board", row("foot-low-board-2p75")),
        ("Low foot - 1.75 mm board", row("foot-low-board-1p75")),
        ("One corner - Perfect hardware", hardware("snug", "perfect")),
        ("One corner - Snug hardware", hardware("snug", "snug")),
        ("One corner - Loose hardware", hardware("loose", "loose")),
    ]
    if not mini:
        for stock, part in (("2.75", "leg-board-2p75"), ("1.75", "leg-board-1p75")):
            plates.append(
                (f"Leg pair - {stock} mm board", [(part, 0, -30), (part, 0, 30)])
            )
    plates.append(
        (
            "Pin width test",
            row("pin-width-perfect-000", "pin-width-snug-010", "pin-width-loose-020"),
        )
    )
    plates.append(
        (
            "Pin interference and bump test",
            row(
                "pin-test-1-interference-010",
                "pin-test-2-interference-020",
                "pin-test-3-snug-bump-150",
                "pin-test-4-snug-bump-200",
            ),
        )
    )
    plates.append(("Perfect pin confirmation", row("pin-perfect")))
    cols = ceil(sqrt(len(plates)))
    dest = OUT / f"Tote Topper V2 - {label}.3mf"
    if mini:
        warn_open_mini(dest.resolve())
    plate_options = {}
    # Start with a prepared project, or carry the last delivery's settings forward.
    with ZipFile(baseline_path or dest) as baseline:
        settings_bytes = baseline.read("Metadata/project_settings.config")
        settings = json.loads(settings_bytes)
        if mini and settings.get("fill_multiline") != "1":
            settings["fill_multiline"] = "1"
            settings_bytes = json.dumps(settings, indent=2, ensure_ascii=False).encode()
        expected_machine = "Bambu Lab A1 mini" if mini else "Snapmaker U1"
        expected_nozzles = [0.2] if mini else [0.4] * 4
        if (
            settings.get("printer_model") != expected_machine
            or list(map(float, settings["nozzle_diameter"])) != expected_nozzles
        ):
            raise ValueError(
                f"Choose a prepared {expected_machine} project with nozzles {expected_nozzles}"
            )
        if not settings.get("print_settings_id") or not all(
            settings.get("filament_settings_id") or [""]
        ):
            raise ValueError(
                f"The {label} baseline needs saved process and filament presets"
            )
        previous = ET.fromstring(
            baseline.read("Metadata/model_settings.config")
        ).findall("plate")
        for key in ("filament_map_mode", "locked", "filament_maps"):
            values = {
                v.get("value")
                for plate in previous
                for v in plate.findall(f"metadata[@key='{key}']")
            }
            if len(values) > 1:
                raise ValueError(
                    f"Mixed per-plate {key} settings require explicit plate mapping"
                )
            if values:
                plate_options[key] = values.pop()
    root = ET.Element(
        tag("model"),
        {
            "unit": "millimeter",
            "xmlns:BambuStudio": "http://schemas.bambulab.com/package/2021",
        },
    )
    for k, v in (
        ("Application", "BambuStudio-02.00.00.00"),
        ("BambuStudio:3mfVersion", "1"),
        ("Title", "Tote Topper V2 - " + label),
    ):
        ET.SubElement(root, tag("metadata"), name=k).text = v
    resources = ET.SubElement(root, tag("resources"))
    build = ET.SubElement(root, tag("build"))
    config = ET.Element("config")
    ident = 0
    for i, (title, layout) in enumerate(plates):
        plate = ET.SubElement(config, "plate")
        meta(plate, "plater_id", i + 1)
        meta(plate, "plater_name", title)
        for key, value in plate_options.items():
            meta(plate, key, value)
        ox = (i % cols) * side * 1.2
        oy = -(i // cols) * side * 1.2
        bounds = []
        for name, x, y in layout:
            ident += 1
            part_file = OUT / "parts" / (name + ".3mf")
            with ZipFile(part_file) as z:
                obj = ET.fromstring(z.read("3D/3dmodel.model")).find(
                    ".//" + tag("object")
                )
                package_types = z.read("[Content_Types].xml")
                rels = z.read("_rels/.rels")
            vtx = obj.findall(".//" + tag("vertex"))
            xy = [(float(v.get("x")), float(v.get("y"))) for v in vtx]
            lo, hi = zip(*[(min(a), max(a)) for a in zip(*xy)])
            for v, (vx, vy) in zip(vtx, xy):
                v.set("x", str(vx - (lo[0] + hi[0]) / 2))
                v.set("y", str(vy - (lo[1] + hi[1]) / 2))
            mesh_id = str(ident * 2 - 1)
            item_id = str(ident * 2)
            obj.set("id", mesh_id)
            resources.append(obj)
            wrapper = ET.SubElement(
                resources, tag("object"), id=item_id, type="model", name=name
            )
            ET.SubElement(
                ET.SubElement(wrapper, tag("components")),
                tag("component"),
                objectid=mesh_id,
            )
            c = ET.SubElement(config, "object", id=item_id)
            meta(c, "name", name)
            meta(c, "extruder", 1)
            if name.startswith("leg-"):
                meta(c, "brim_type", "outer_only")
                meta(c, "brim_width", "5")
            part = ET.SubElement(c, "part", id=mesh_id, subtype="normal_part")
            meta(part, "name", name)
            ET.SubElement(
                build,
                tag("item"),
                objectid=item_id,
                printable="1",
                transform=f"1 0 0 0 1 0 0 0 1 {ox+side/2+x} {oy+side/2+y} 0",
            )
            inst = ET.SubElement(plate, "model_instance")
            for k, v in (
                ("object_id", item_id),
                ("instance_id", 0),
                ("identify_id", ident),
            ):
                meta(inst, k, v)
            margin = 5 if name.startswith("leg-") else 0
            wx = (hi[0] - lo[0]) / 2 + margin
            wy = (hi[1] - lo[1]) / 2 + margin
            assert abs(x) + wx < side / 2 and abs(y) + wy < side / 2, name
            assert all(
                abs(x - a) > wx + w or abs(y - b) > wy + h for a, b, w, h in bounds
            ), name
            bounds.append((x, y, wx, wy))
    scratch = OUT.parents[2] / ".tmp/tote-release"
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        dir=scratch, suffix=".3mf", delete=False
    ) as temporary:
        output = Path(temporary.name)
    with ZipFile(output, "w", ZIP_DEFLATED) as z:
        for path, node in (
            ("3D/3dmodel.model", root),
            ("Metadata/model_settings.config", config),
        ):
            z.writestr(path, ET.tostring(node, encoding="utf-8", xml_declaration=True))
        z.writestr("Metadata/project_settings.config", settings_bytes)
        manifest = ET.fromstring(package_types)
        namespace = manifest.tag.split("}")[0] + "}"
        ET.SubElement(
            manifest,
            namespace + "Default",
            Extension="config",
            ContentType="application/octet-stream",
        )
        z.writestr(
            "[Content_Types].xml",
            ET.tostring(manifest, encoding="utf-8", xml_declaration=True),
        )
        z.writestr("_rels/.rels", rels)
    output.replace(dest)
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mini-baseline", type=Path)
    parser.add_argument("--u1-baseline", type=Path)
    args = parser.parse_args()
    for printer in ("mini", "u1"):
        print(
            project(
                printer, args.mini_baseline if printer == "mini" else args.u1_baseline
            )
        )
