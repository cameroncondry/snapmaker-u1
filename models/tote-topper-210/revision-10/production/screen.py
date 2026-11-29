"""Run the repository's pinned native PETG geometric screen, in print coordinates."""

import json
from pathlib import Path
from build123d import import_step
from cad_khana.printability.inspect import inspect
from cad_khana.printability.methods import FDM

OUT = Path(__file__).resolve().parent
WORK = OUT.parents[3] / ".tmp/r10-final"


def main():
    result = {}
    paths = sorted((WORK / "inspection-input").glob("*.step"))
    assert len(paths) == 8
    for path in paths:
        try:
            inspect(
                import_step(path),
                method=FDM(up_axis=(0, 0, 1), wall_min_mm=1.5, overhang_max_deg=45),
                out=str(WORK / "inspection-output"),
                name=path.stem,
            )
        except SystemExit as error:
            if error.code != 1:
                raise
        data = json.loads(
            (
                WORK / "inspection-output" / (path.stem + "-printability.json")
            ).read_text()
        )
        result[path.stem] = {
            k: data[k] for k in ("min_wall_mm", "min_wall_at", "overhang", "assertions")
        }
        print(
            path.stem,
            round(data["min_wall_mm"], 3),
            round(data["overhang"]["max_angle_deg"], 2),
            flush=True,
        )
    (OUT / "fdm-screen.json").write_text(json.dumps(result, indent=2) + "\n")
    if any(not a["passed"] for report in result.values() for a in report["assertions"]):
        raise SystemExit("Review the named witness points in fdm-screen.json.")


if __name__ == "__main__":
    main()
