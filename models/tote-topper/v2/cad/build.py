"""Generate both panel families, two service fits and their assembled references."""

import json, sys
from pathlib import Path
import cadquery as cq
import geometry as g

OUT = Path(__file__).resolve().parents[1]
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


def plate_views(plate):
    render_scene(
        [
            (plate, (0.27, 0.44, 0.35)),
            (plate.translate((0, 0, g.PLATE_HEIGHT)), (0.80, 0.62, 0.36)),
        ],
        OUT / "cad" / "stacked-plates.png",
        focus=(0, 0, 16),
        scale=6.0,
    )
    key = g.key(0.1).translate((0, 0, -g.HALF))
    pin = g.frame(g.production_pin("snug").translate((0, 0, -g.SLAB / 2)), g.PIN_Z)
    clip = (
        cq.Workplane("XY")
        .box(180, 90, 80)
        .translate((0, -45, 0))
        .rotate((0, 0, 0), (0, 0, 1), 45)
    )
    render_scene(
        [
            (plate.cut(clip), (0.27, 0.44, 0.35)),
            (key.cut(clip), (0.74, 0.56, 0.34)),
            (pin, (0.36, 0.53, 0.71)),
        ],
        OUT / "cad" / "plate-pin-section.png",
        focus=(0, 0, 5),
        scale=7.2,
    )


def main():
    (OUT / "validation").mkdir(exist_ok=True)
    steps = WORK / "v2-steps"
    steps.mkdir(exist_ok=True, parents=True)
    report = {}

    def save(name, part, inspect=True):
        folder = OUT / "parts"
        folder.mkdir(exist_ok=True, parents=True)
        report[f"parts/{name}"] = export(
            folder, name, part, (180, 180, 180) if "mini" in name else (270, 270, 270)
        )
        if inspect:
            cq.exporters.export(part, str(steps / (name + ".step")))
        print(name, flush=True)

    plate = g.plate()
    plate_views(plate)
    vent = g.foot()
    tool = g.pusher()
    save("plate", plate)
    save("foot-vent", vent)
    save("pin-pusher", tool)
    fits = {}
    for label, gap in g.FITS.items():
        k, p = g.key(gap), g.production_pin(label)
        save("key-" + label, k)
        save("pin-" + label, p)
        fits[label] = k, p
    save("pin-snug-095", g.pin(0.1, 0.95))
    save("pin-perfect", g.production_pin("perfect"))
    for name, gap in g.TRIAL_PINS.items():
        save(name, g.trial_pin(gap))
    for name, total_gap in g.WIDTH_TRIALS.items():
        save(name, g.width_trial_pin(total_gap))
    for name, params in g.DETENT_TRIALS.items():
        save(name, g.width_trial_pin(*params))
    save("gauge-cardboard", g.gauge())
    for family, (_, width) in g.PANELS.items():
        post = g.leg(width)
        side = g.side_print(post)
        low = g.foot(width)
        save("leg-" + family, side)
        save(
            "leg-" + family + "-mini",
            side.rotate((0, 0, 0), (0, 0, 1), 45),
            False,
        )
        save("foot-low-" + family, low)
        for style, base in (("vent", vent), ("low", low)):
            for label, (key, pin) in fits.items():
                parts = assembly(post, base, plate, key, pin)
                name = f"{family}-{style}-{label}"
                folder = OUT / "cad"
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
        OUT / "cad" / "assembly.png",
        focus=(0, 0, 106),
        scale=3.35,
    )
    section = (
        g.leg(g.PANELS["board-2p75"][1])
        .intersect(cq.Workplane("XY").box(80, 80, 30, centered=(True, True, False)))
        .rotate((0, 0, 15), (1, 1, 15), 180)
    )
    mask = cq.Workplane("XY").box(100, 80, 80).translate((0, -46, 20))
    render_scene(
        [
            (section.cut(mask), (0.88, 0.47, 0.17)),
            (g.key(0.1).translate((35, 0, 0)), (0.25, 0.36, 0.45)),
        ],
        OUT / "cad" / "socket-section.png",
        focus=(12, -3, 14),
        scale=9,
    )
    (OUT / "validation" / "mesh-checks.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
