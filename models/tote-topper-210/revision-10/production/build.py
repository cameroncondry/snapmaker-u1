"""Export common parts once and two matched hardware-free fit kits."""

import json
import shutil
from pathlib import Path
import cadquery as cq
from model import (
    OUT,
    R09,
    C,
    SEAT,
    KEY_BOTTOM,
    LEG_PIN_Z,
    FITS,
    assembled,
    common_parts,
    pin,
    top_key,
    previous,
)

WORK = OUT.parents[3] / ".tmp/r10-final"


def export(folder, name, part, metrics):
    folder.mkdir(exist_ok=True)
    previous.r8.prior.OUT = folder
    attrs = previous.r8.prior.export(name, part, (180.001, 180.001, 180))
    metrics[str((folder / name).relative_to(OUT))] = attrs
    # Native wall and overhang checks use the delivered orientation of each unique part.
    if not ("coupon" in name or "mini-diagonal" in name):
        cq.exporters.export(
            part, str(WORK / "inspection-input" / (folder.name + "-" + name + ".step"))
        )


def main():
    (WORK / "inspection-input").mkdir(parents=True, exist_ok=True)
    common = common_parts()
    leg = common["leg"]
    foot = common["foot"]
    side = previous.r8.as_printed_side(leg)
    dest = OUT / "common"
    dest.mkdir(exist_ok=True)
    metrics = {}
    for ext in ("3mf", "stl"):
        name = "01-corner-fit-saddle." + ext
        shutil.copyfile(R09 / name, dest / name)
    for name, part in (
        ("leg-side", side),
        ("leg-mini-diagonal", side.rotate((0, 0, 0), (0, 0, 1), 45)),
        ("foot", foot),
        (
            "lower-leg-coupon",
            previous.r8.as_printed_side(
                leg.intersect(previous.r8.box(50, 50, 31, SEAT))
            ),
        ),
    ):
        export(dest, name, part, metrics)
    for label, gap in FITS.items():
        kit = OUT / ("fit-" + label)
        a = assembled(common, gap)
        for name, part in (
            ("top-key", top_key(gap)),
            ("bottom-key", a["bottom_key"].translate((0, 0, -KEY_BOTTOM))),
            ("pin-print-two", pin(gap)),
        ):
            export(kit, f"{name}-{label}", part, metrics)
        assembly = cq.Assembly(name="Tote Topper 210 production " + label)
        for name, part in a.items():
            assembly.add(part, name=name)
        assembly.export(str(kit / f"tote-topper-{label}.step"))
    (OUT / "mesh-checks.json").write_text(json.dumps(metrics, indent=2) + "\n")
    a = assembled(common, 0)
    green = (0.30, 0.48, 0.40)
    gold = (0.95, 0.74, 0.32)
    blue = (0.38, 0.57, 0.74)
    clay = (0.91, 0.43, 0.24)

    def render(items, dest, focus, scale):
        previous.r8.render_scene(
            [(p.rotate((C, C, 0), (C, C, 1), -90), c) for p, c in items],
            OUT / dest,
            focus=focus,
            scale=scale,
        )

    render(
        [
            (a["plate"], clay),
            (a["leg"], green),
            (a["foot"], green),
            (a["upper_key"], blue),
            (a["bottom_key"], blue),
            (a["foot_pin"], gold),
            (a["leg_pin"], gold),
        ],
        "assembled.png",
        (C, C, 110),
        3.15,
    )
    sample = leg.intersect(previous.r8.box(50, 50, 30, SEAT))
    render(
        [
            (foot, green),
            (a["bottom_key"].translate((0, 0, 27)), blue),
            (sample.translate((0, 0, 61)), green),
            (a["foot_pin"].translate((29, 29, 0)), gold),
            (a["leg_pin"].translate((29, 29, 61)), gold),
        ],
        "lower-joint.png",
        (30, 34, 56),
        4.5,
    )


if __name__ == "__main__":
    main()
