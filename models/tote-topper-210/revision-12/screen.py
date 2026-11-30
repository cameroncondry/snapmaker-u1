"""Screen changed geometry in print orientation with the repository's pinned FDM tooling."""

import json
from pathlib import Path
from build123d import import_step
from cad_khana.printability.inspect import inspect
from cad_khana.printability.methods import FDM

OUT = Path(__file__).resolve().parent
WORK = OUT.parents[2] / ".tmp/tote-r12"


def main():
    result = {}
    names = ["pin-pusher"] + [
        f"{part}-{fit}"
        for part in ("top-key", "bottom-key", "pin")
        for fit in ("0p00", "0p10")
    ]
    for name in names:
        try:
            inspect(
                import_step(WORK / "steps" / f"{name}.step"),
                method=FDM(up_axis=(0, 0, 1), wall_min_mm=1.5, overhang_max_deg=45),
                out=str(WORK / "screen"),
                name=name,
            )
        except SystemExit as error:
            if error.code != 1:
                raise
        data = json.loads((WORK / "screen" / f"{name}-printability.json").read_text())
        result[name] = {
            k: data[k] for k in ("min_wall_mm", "min_wall_at", "overhang", "assertions")
        }
    (OUT / "fdm-screen.json").write_text(json.dumps(result, indent=2) + "\n")
    for name, report in result.items():
        print(name, report["min_wall_mm"], report["overhang"]["max_angle_deg"])
    if any(not a["passed"] for r in result.values() for a in r["assertions"]):
        raise SystemExit("Review the witnesses in fdm-screen.json.")


if __name__ == "__main__":
    main()
