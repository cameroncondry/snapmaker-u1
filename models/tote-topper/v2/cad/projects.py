"""Build unsliced, named-plate projects with the installed printer profiles."""

from math import ceil, sqrt
from pathlib import Path
import json
import sys
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

OUT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OUT.parent / "tools"))
import dry_slice

CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
ET.register_namespace("", CORE)


def tag(name):
    return "{" + CORE + "}" + name


def meta(node, key, value):
    ET.SubElement(node, "metadata", key=key, value=str(value))


def project(printer):
    mini = printer == "mini"
    side = 180 if mini else 270
    label = "A1 Mini" if mini else "U1"
    suffix = "-mini" if mini else ""

    def row(*names):
        return [(n, (i - (len(names) - 1) / 2) * 43, 0) for i, n in enumerate(names)]

    def hardware(fit):
        return [("key-" + fit, x, -17) for x in (-16, 16)] + [
            ("pin-" + fit, x, y) for x in (-23, 23) for y in (8, 22)
        ]

    plates = [
        ("01 Cardboard gauges", row("gauge-amazon", "gauge-spool")),
        (
            "02 Pin comparison",
            [
                ("pin-snug", -24, -12),
                ("pin-snug-095", 24, -12),
                ("key-snug", -28, 17),
                ("pin-pusher", 17, 17),
            ],
        ),
        ("03 Short joint", [("coupon-amazon", -32, 0), ("coupon-spool", 32, 0)]),
        ("04 Top plate", row("plate")),
        ("05 Vent foot", row("foot-vent")),
        ("06 Leg - 2.75 mm board", row("leg-amazon" + suffix)),
        ("07 Leg - 1.75 mm board", row("leg-spool" + suffix)),
        ("08 Low foot - 2.75 mm board", row("foot-low-amazon")),
        ("09 Low foot - 1.75 mm board", row("foot-low-spool")),
        ("10 One corner - Snug hardware", hardware("snug")),
        ("11 One corner - Loose hardware", hardware("loose")),
    ]
    cols = ceil(sqrt(len(plates)))
    app, vendor, machine, process, filament = dry_slice.MINI if mini else dry_slice.U1
    profiles = (
        Path("/Applications") / (app + ".app") / "Contents/Resources/profiles" / vendor
    )
    settings = {}
    for kind, name in (
        ("machine", machine),
        ("process", process),
        ("filament", filament),
    ):
        config = dry_slice.flattened(profiles / kind, name)
        if mini and kind == "filament":
            saved = (
                dry_slice.ROOT.parent
                / "calibration/results/2026-11-05-petg-hf-black-a1m-0.2mm/BBL PETG HF 02 - CM.json"
            )
            custom = json.loads(saved.read_text())
            for k in config.keys() & custom.keys():
                if k not in (
                    "name",
                    "version",
                    "from",
                    "setting_id",
                    "filament_settings_id",
                ):
                    config[k] = custom[k]
        settings.update(
            {
                k: v
                for k, v in config.items()
                if k
                not in (
                    "type",
                    "name",
                    "from",
                    "version",
                    "instantiation",
                    "setting_id",
                    "inherits",
                )
            }
        )
    settings.update(
        printer_settings_id=machine,
        print_settings_id=process,
        filament_settings_id=[filament],
        enable_support="0",
        enable_prime_tower="0",
        brim_type="no_brim",
        skirt_loops="0",
        curr_bed_type="Textured PEI Plate" if mini else "High Temp Plate",
    )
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
            if mini and name.startswith("coupon-"):
                xy = [((x - y) / sqrt(2), (x + y) / sqrt(2)) for x, y in xy]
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
    dest = OUT / f"Tote Topper V2 - {label}.3mf"
    with ZipFile(dest, "w", ZIP_DEFLATED) as z:
        for path, node in (
            ("3D/3dmodel.model", root),
            ("Metadata/model_settings.config", config),
        ):
            z.writestr(path, ET.tostring(node, encoding="utf-8", xml_declaration=True))
        z.writestr("Metadata/project_settings.config", json.dumps(settings, indent=2))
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
    return dest


if __name__ == "__main__":
    for printer in ("mini", "u1"):
        print(project(printer))
