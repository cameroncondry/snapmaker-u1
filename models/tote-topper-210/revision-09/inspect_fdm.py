"""Screen the four production solids in their supplied printing orientations."""

import json
from pathlib import Path
from build123d import import_step
from cad_khana.printability.inspect import inspect
from cad_khana.printability.methods import FDM

OUT = Path(__file__).resolve().parent
WORK = OUT.parents[2] / ".tmp/r09"


def main():
    results = {}
    for path in sorted(WORK.glob("*.step")):
        try:
            inspect(
                import_step(path),
                method=FDM(up_axis=(0, 0, 1), wall_min_mm=1.5, overhang_max_deg=45),
                out=str(WORK / "inspection"),
                name=path.stem,
            )
        except SystemExit as e:
            if e.code != 1:
                raise
        raw = json.loads(
            (WORK / "inspection" / (path.stem + "-printability.json")).read_text()
        )
        results[path.stem] = {
            k: raw[k] for k in ("min_wall_mm", "min_wall_at", "overhang", "assertions")
        }
    assert len(results) == 4
    (OUT / "fdm-screen.json").write_text(json.dumps(results, indent=2) + "\n")
    failures = [
        (name, a["detail"])
        for name, report in results.items()
        for a in report["assertions"]
        if not a["passed"]
    ]
    if failures:
        raise SystemExit(f"Review wall or overhang findings: {failures}")


if __name__ == "__main__":
    main()
