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

    trials = ["pin-perfect", "pin-interference-005", "pin-interference-010"]
    plates = [
        (
            "Pin experiment and cardboard fit",
            [(name, x, -9) for name, x in zip(trials, (-43, 0, 43))]
            + [("gauge-cardboard", 0, 12)],
        ),
        (
            "Key, pin fits and pusher",
            [
                ("pin-loose", -43, -22),
                ("pin-snug", 0, -22),
                ("pin-snug-095", 43, -22),
                *[(name, x, -5) for name, x in zip(trials, (-43, 0, 43))],
                ("key-snug", -32, 19),
                ("pin-pusher", 20, 19),
            ],
        ),
        ("Top plate", row("plate")),
        ("Vent foot", row("foot-vent")),
        ("Low foot - 2.75 mm board", row("foot-low-board-2p75")),
        ("Low foot - 1.75 mm board", row("foot-low-board-1p75")),
        ("One corner - Snug hardware", hardware("snug")),
        ("One corner - Loose hardware", hardware("loose")),
        ("Leg - 2.75 mm board", row("leg-board-2p75" + suffix)),
        ("Leg - 1.75 mm board", row("leg-board-1p75" + suffix)),
    ]
    cols = ceil(sqrt(len(plates)))
    app, vendor, machine, _, _ = dry_slice.MINI if mini else dry_slice.U1
    profiles = (
        Path("/Applications") / (app + ".app") / "Contents/Resources/profiles" / vendor
    )
    machine_config = dry_slice.flattened(profiles / "machine", machine)
    settings = {
        k: machine_config[k]
        for k in (
            "printer_model",
            "printer_variant",
            "nozzle_diameter",
            "printable_area",
            "printable_height",
            "bed_exclude_area",
        )
        if k in machine_config
    }
    settings["printer_settings_id"] = machine
    # Both native readers require these metadata slots even for a layout-only project.
    settings.update(print_settings_id="", filament_settings_id=[""])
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
