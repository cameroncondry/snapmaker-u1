"""khana run printability.py. Inspect both edited parts in their delivered orientations."""

import os
from pathlib import Path
from math import sqrt
from build123d import import_step
from assembly import WORK, solids
from cad_khana.printability.inspect import inspect
from cad_khana.printability.methods import FDM

design = os.environ.get("TOPPER_FDM_CONTROL", "deeper")
assert design in ("r08", "deeper")
parts = (
    solids()
    if design == "deeper"
    else {n: import_step(WORK / (n + ".step")) for n in ("base", "post")}
)
for name, up in [("post", (1 / sqrt(2), 1 / sqrt(2), 0)), ("base", (0, 0, 1))]:
    inspect(
        parts[name],
        method=FDM(up_axis=up, wall_min_mm=1.5, overhang_max_deg=45),
        out=str(
            Path(os.environ.get("TOPPER_REPORT_DIR", WORK)) / (design + "-printability")
        ),
        name=name,
    )
