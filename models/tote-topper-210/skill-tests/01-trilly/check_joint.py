"""Use TrillyD13's designated assembly checker on the modified foot and stock parts."""

from itertools import combinations
from pathlib import Path
from build123d import import_step
from cad_khana.mechanism.assembly import Assembly

WORK = Path(__file__).resolve().parents[4] / ".tmp/skill-trials"


def assembly():
    check = Assembly()
    names = ("plate", "post", "base", "locator", "pin")
    for name in names:
        path = WORK / ("trilly-foot.step" if name == "base" else name + ".step")
        check = check.with_part(name, import_step(path))
    for a, b in combinations(names, 2):
        check = check.assert_no_interference(a, b)
    return check.assert_distance("post", "base", max_mm=0.001)
