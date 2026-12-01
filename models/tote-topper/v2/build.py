"""Generate both panel families, two service fits and their assembled references."""

import json, sys
from pathlib import Path
import cadquery as cq
import geometry as g

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "tools"))
from mesh_export import export
from render import render_scene

WORK = OUT.parents[2] / ".tmp/tote-release"


def assembly(post, foot, plate, key, pin):
    top = g.SEAT - g.SLAB
    fitted = pin.translate((0, 0, -g.SLAB / 2))
    parts = {
        "foot": foot,
        "post": post.translate((0, 0, g.GROUP)),
        "plate": plate.translate((0, 0, top)),
        "lower_key": key.translate((0, 0, g.GROUP - g.HALF)),
        "upper_key": key.translate((0, 0, top - g.HALF)),
    }
    for name, z in (
        ("foot_pin", g.GROUP - g.PIN_Z),
        ("lower_pin", g.GROUP + g.PIN_Z),
        ("upper_pin", top - g.PIN_Z),
        ("plate_pin", top + g.PIN_Z),
    ):
        parts[name] = g.frame(fitted, z)
    return parts


def main():
    steps = WORK / "v2-steps"
    steps.mkdir(exist_ok=True, parents=True)
    report = {}

    def save(group, name, part, inspect=True):
        folder = OUT / group
        folder.mkdir(exist_ok=True, parents=True)
        report[f"{group}/{name}"] = export(
            folder, name, part, (180, 180, 180) if "mini" in name else (270, 270, 270)
        )
        if inspect:
            cq.exporters.export(part, str(steps / (name + ".step")))
        print(name, flush=True)

    plate = g.plate()
    vent = g.foot()
    tool = g.pusher()
    save("common", "plate", plate)
    save("common", "foot-vent", vent)
    save("common", "pin-pusher", tool)
    fits = {}
    for label, gap in g.FITS.items():
        k, p = g.key(gap), g.pin(gap)
        save(label, "key-" + label, k)
        save(label, "pin-" + label, p)
        fits[label] = k, p
    for family, (nominal, width) in g.PANELS.items():
        post = g.leg(width)
        side = g.side_print(post)
        low = g.foot(width)
        save(family, "leg-" + family, side)
        save(
            family,
            "leg-" + family + "-mini",
            side.rotate((0, 0, 0), (0, 0, 1), 45),
            False,
        )
        save(family, "foot-low-" + family, low)
        save(family, "gauge-" + family, g.gauge(nominal))
        save(family, "coupon-" + family, g.side_print(g.leg(width, 30, True)))
        for style, base in (("vent", vent), ("low", low)):
            for label, (key, pin) in fits.items():
                parts = assembly(post, base, plate, key, pin)
                name = f"{family}-{style}-{label}"
                folder = OUT / "assemblies"
                folder.mkdir(exist_ok=True)
                assy = cq.Assembly(name=name)
                for id, part in parts.items():
                    assy.add(part, name=id)
                assy.export(str(folder / (name + ".step")))
    colors = {
        "post": (0.91, 0.44, 0.15),
        "foot": (0.23, 0.48, 0.32),
        "plate": (0.23, 0.48, 0.32),
    }
    render_scene(
        [(s, colors.get(n, (0.24, 0.24, 0.28))) for n, s in parts.items()],
        OUT / "assembly.png",
        focus=(0, 0, 106),
        scale=3.35,
    )
    section = g.leg(g.PANELS["amazon"][1], 30, True).rotate((0, 0, 15), (1, 1, 15), 180)
    mask = cq.Workplane("XY").box(100, 80, 80).translate((0, -46, 20))
    render_scene(
        [
            (section.cut(mask), (0.88, 0.47, 0.17)),
            (g.key(0.1).translate((35, 0, 0)), (0.25, 0.36, 0.45)),
        ],
        OUT / "socket-section.png",
        focus=(12, -3, 14),
        scale=9,
    )
    (OUT / "mesh-checks.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
