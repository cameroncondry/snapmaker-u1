"""Locate U1 toolpaths near the CAD wall-screen witnesses on two adjacent layers."""

import json
from math import hypot
from pathlib import Path
import re

OUT = Path(__file__).resolve().parents[1]
JOBS = OUT.parents[2] / ".tmp/tote-release/slice/v2/u1"
WORD = re.compile(r"([XYE])(-?[.\d]+)")


def distance(point, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(
        0,
        min(1, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / (dx * dx + dy * dy)),
    )
    return hypot(point[0] - a[0] - t * dx, point[1] - a[1] - t * dy)


def inspect(path, bounds, witness):
    data = path.read_text()
    outline = json.loads(
        re.search(r"EXCLUDE_OBJECT_DEFINE .*?POLYGON=(\[.*\])", data)[1]
    )
    offset = [min(p[i] for p in outline) - bounds[0][i] for i in (0, 1)]
    for i in (0, 1):
        assert abs(max(p[i] for p in outline) - offset[i] - bounds[1][i]) < 0.15
    point = [witness[i] + offset[i] for i in (0, 1)]
    layers = [float(v) for v in re.findall(r"^;Z:([\d.]+)", data, re.M)]
    # Screen a layer just inside the surface and the one below it.
    index = min(range(len(layers)), key=lambda i: abs(layers[i] - 0.1 - witness[2]))
    focus = layers[max(0, index - 1) : index + 1]
    records = {z: {} for z in focus}
    xy = (0, 0)
    z = None
    kind = ""
    for line in data.splitlines():
        if line.startswith(";Z:"):
            z = float(line[3:])
        elif line.startswith(";TYPE:"):
            kind = line[6:].strip()
        elif line.startswith(("G0 ", "G1 ")):
            args = dict((k, float(v)) for k, v in WORD.findall(line.split(";")[0]))
            end = (args.get("X", xy[0]), args.get("Y", xy[1]))
            if z in records and kind != "Custom" and args.get("E", 0) > 0 and end != xy:
                d = distance(point, xy, end)
                if d <= 2:
                    records[z][kind] = min(records[z].get(kind, 2), round(d, 3))
            xy = end
    assert records and all(r for r in records.values()), (path, witness, records)
    return records


if __name__ == "__main__":
    screen = json.loads((OUT / "validation" / "fdm-screen.json").read_text())
    meshes = json.loads((OUT / "validation" / "mesh-checks.json").read_text())
    report = {}
    for name, entry in screen.items():
        group = next(k for k in meshes if k.endswith("/" + name))
        job = JOBS / group
        file = max(job.glob("run-*/*.gcode"), key=lambda f: f.stat().st_mtime)
        report[name] = inspect(file, meshes[group]["bounds_mm"], entry["min_wall_at"])
    (OUT / "validation" / "layer-witnesses.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
