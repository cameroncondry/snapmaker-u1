"""Check native test outcomes, including the intended failure and its location."""

import json
from pathlib import Path

TEST = Path(__file__).resolve().parent


def report(relative):
    return json.loads((TEST / relative).read_text())


def main():
    for path, count in [
        ("01-trilly/assembly-check.json", 11),
        ("03-khana/mechanism.json", 12),
    ]:
        result = report(path)
        assert result["status"] == "ok" and len(result["assertions"]) == count
        assert all(a["passed"] is True for a in result["assertions"])
    bad = report("03-khana/oversized-control.json")
    failures = [a["name"] for a in bad["assertions"] if a["passed"] is False]
    assert bad["status"] == "assertion_failed" and failures == [
        "no_interference:post/base"
    ], failures
    for part in ("base", "post"):
        old, new = [report(f"03-khana/{d}-{part}-fdm.json") for d in ("r08", "deeper")]
        for result in (old, new):
            assert [(v["name"], v["passed"]) for v in result["assertions"]] == [
                ("wall_min:1.5", False),
                ("overhang_max:45", True),
            ]
        assert abs(old["min_wall_mm"] - new["min_wall_mm"]) < 0.001
        # Symmetry-related bore edges may exchange x and y between kernels.
        ox, oy, oz = old["min_wall_at"]
        nx, ny, nz = new["min_wall_at"]
        assert abs(oz - nz) < 0.01 and all(
            abs(a - b) < 0.01 for a, b in zip(sorted([ox, oy]), sorted([nx, ny]))
        )
    print("PASS: native assembly checks, oversized control and inherited wall findings")


if __name__ == "__main__":
    main()
