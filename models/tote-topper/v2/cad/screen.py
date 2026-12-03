"""Screen changed geometry in print orientation with the repository's pinned FDM tooling."""

import json
from pathlib import Path
from build123d import import_step
from cad_khana.printability.inspect import inspect
from cad_khana.printability.methods import FDM

OUT = Path(__file__).resolve().parents[1]
WORK = OUT.parents[2] / ".tmp/tote-release"


def main():
    result = {}
    names = sorted(p.stem for p in (WORK / "v2-steps").glob("*.step"))
    expected = json.loads((OUT / "validation/mesh-checks.json").read_text())
    assert names == sorted(
        Path(part).name for part in expected if not part.endswith("-mini")
    ), names
    for name in names:
        try:
            inspect(
                import_step(WORK / "v2-steps" / f"{name}.step"),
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
    (OUT / "validation" / "fdm-screen.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    for name, report in result.items():
        print(name, report["min_wall_mm"], report["overhang"]["max_angle_deg"])
    if any(not a["passed"] for r in result.values() for a in r["assertions"]):
        raise SystemExit("Review the witnesses in fdm-screen.json.")


if __name__ == "__main__":
    main()
