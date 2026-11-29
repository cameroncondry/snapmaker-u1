"""Produce the full revision directory, preserving unchanged printable files exactly."""

import json
import shutil
import cadquery as cq
from joint import (
    BASE,
    OUT,
    WORK,
    C,
    TOP,
    cad,
    r10,
    top_key,
    leg,
    upper_coupon,
    assembly,
)


def main():
    steps = WORK / "steps"
    steps.mkdir(parents=True, exist_ok=True)
    metrics = {}
    baseline = json.loads((BASE / "mesh-checks.json").read_text())

    def preserve(group, name, new_name=None):
        dest = OUT / group
        dest.mkdir(exist_ok=True)
        for ext in ("3mf", "stl"):
            shutil.copyfile(
                BASE / group / f"{name}.{ext}", dest / f"{new_name or name}.{ext}"
            )
        if f"{group}/{name}" in baseline:
            metrics[f"{group}/{new_name or name}"] = baseline[f"{group}/{name}"]

    def export(group, name, part, screen=True):
        dest = OUT / group
        dest.mkdir(exist_ok=True)
        cad.r8.prior.OUT = dest
        metrics[f"{group}/{name}"] = cad.r8.prior.export(
            name, part, (180.001, 180.001, 180)
        )
        if screen:
            cq.exporters.export(part, str(steps / (name + ".step")))

    post = leg()
    flat = cad.r8.as_printed_side(post)
    coupon = upper_coupon(post)
    for name in ("01-corner-fit-saddle", "foot", "lower-leg-coupon"):
        preserve("common", name)
    export("common", "leg-side", flat)
    export("common", "leg-mini-diagonal", flat.rotate((0, 0, 0), (0, 0, 1), 45), False)
    export("common", "upper-leg-coupon", cad.r8.as_printed_side(coupon))
    for label, gap in r10.FITS.items():
        group = "fit-" + label
        preserve(group, "bottom-key-" + label)
        preserve(group, "pin-print-two-" + label, "pin-" + label)
        export(group, "top-key-" + label, top_key(gap))
        parts = assembly(post, gap)
        assy = cq.Assembly(name="Tote Topper 210 revision 11 " + label)
        for name, part in parts.items():
            assy.add(part, name=name)
        assy.export(str(OUT / group / f"tote-topper-{label}.step"))
    (OUT / "mesh-checks.json").write_text(json.dumps(metrics, indent=2) + "\n")
    parts = assembly(post, 0)
    green, gold, blue, clay = (
        (0.30, 0.48, 0.40),
        (0.95, 0.74, 0.32),
        (0.38, 0.57, 0.74),
        (0.91, 0.43, 0.24),
    )

    def render(items, path, focus, scale):
        cad.r8.render_scene(
            [(s.rotate((C, C, 0), (C, C, 1), -90), color) for s, color in items],
            OUT / path,
            focus=focus,
            scale=scale,
        )

    colors = dict(
        plate=clay,
        leg=green,
        foot=green,
        upper_key=blue,
        bottom_key=blue,
        top_pin=gold,
        leg_pin=gold,
        foot_pin=gold,
    )
    render(
        [(s, colors[name]) for name, s in parts.items()],
        "assembled.png",
        (C, C, 110),
        3.15,
    )
    render(
        [
            (coupon, green),
            (parts["upper_key"].translate((0, 0, 28)), blue),
            (parts["plate"].translate((0, 0, 45)), clay),
            (parts["top_pin"].translate((24, 24, 0)), gold),
        ],
        "upper-joint.png",
        (C, C, TOP + 9),
        6.0,
    )
    shutil.copyfile(BASE / "lower-joint.png", OUT / "lower-joint.png")


if __name__ == "__main__":
    main()
