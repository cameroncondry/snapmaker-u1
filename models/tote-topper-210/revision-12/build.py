"""Export only the seven changed or new printable meshes and a service preview."""

import json
import cadquery as cq
from parts import OUT, WORK, NOSE, cad, r10, printable, pusher, pin


def main():
    steps = WORK / "steps"
    steps.mkdir(exist_ok=True, parents=True)
    report = {}
    for group, name, part in printable():
        dest = OUT / group
        dest.mkdir(exist_ok=True)
        cad.r8.prior.OUT = dest
        report[f"{group}/{name}"] = cad.r8.prior.export(name, part, (180, 180, 180))
        cq.exporters.export(part, str(steps / f"{name}.step"))
    (OUT / "mesh-checks.json").write_text(json.dumps(report, indent=2) + "\n")
    # Service view from the side, with the key and shell removed to show contact.
    items = [
        (pin(0), (0.93, 0.64, 0.23)),
        (
            pusher().translate((24.95, 0, (r10.SHAFT_BORE - NOSE) / 2)),
            (0.27, 0.58, 0.55),
        ),
    ]
    cad.r8.render_scene(
        items, OUT / "pin-and-pusher.png", focus=(27, 0, 2.1), scale=7.5
    )


if __name__ == "__main__":
    main()
