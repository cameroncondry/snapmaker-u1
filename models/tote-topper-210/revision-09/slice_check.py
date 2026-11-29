"""Dry slice the seven production and test parts with both installed desktop profiles."""

from concurrent.futures import ThreadPoolExecutor
import json
import math
import re
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "skill-tests"))
import dry_slice
from compare import inspect_gcode


def bridge_span(path):
    """Cross the longest labelled bridge with straight extrusion roads on the preceding layer."""
    here = (0.0, 0.0)
    layer = []
    previous = []
    witness = None
    longest = 0.0
    feature = ""
    z = 0.0
    for line in path.read_text().splitlines():
        if line.startswith(("; Z_HEIGHT:", ";Z:")):
            previous, layer = layer, []
            z = float(line.partition(":")[2])
        if line.startswith(("; FEATURE:", ";TYPE:")):
            feature = line.partition(":")[2].strip()
        if not line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
            continue
        words = dict(
            (w[0], float(w[1:]))
            for w in line.split(";")[0].split()[1:]
            if re.fullmatch(r"[XYE]-?[\d.]+", w)
        )
        there = (words.get("X", here[0]), words.get("Y", here[1]))
        if line.startswith("G1 ") and words.get("E", 0) > 0 and there != here:
            layer.append((here, there))
            if feature == "Bridge" and math.dist(here, there) > longest:
                longest = math.dist(here, there)
                witness = (here, there, previous, z)
        here = there
    if witness is None:
        return None
    a, b, roads, z = witness
    dx, dy = b[0] - a[0], b[1] - a[1]
    stops = [0.0, longest]
    for c, d in roads:
        ux, uy = d[0] - c[0], d[1] - c[1]
        det = dx * uy - dy * ux
        if abs(det) < 1e-8:
            continue
        vx, vy = c[0] - a[0], c[1] - a[1]
        t, u = (vx * uy - vy * ux) / det, (vx * dy - vy * dx) / det
        if 0 <= t <= 1 and 0 <= u <= 1:
            stops.append(t * longest)
    stops = sorted(set(stops))
    return dict(
        layer_z_mm=z,
        straight_road_crossings=len(stops) - 2,
        longest_interval_mm=round(max(y - x for x, y in zip(stops, stops[1:])), 2),
    )


def run(job):
    printer, mesh = job
    post = mesh.stem == "01-post-side"
    brim = post or mesh.name.startswith(("05", "07"))
    path = dry_slice.slice_part(printer, mesh, brim, printer == "mini" and brim)
    data = inspect_gcode(path)
    if data["max_bridge_tagged_move_chord_mm"] > 8:
        data["longest_bridge_tagged_move_spot_check"] = bridge_span(path)
    if brim:
        bounds = data["brim_centrelines_xy_mm"]
        bed = 180 if printer == "mini" else 270
        assert bounds and all(0 < a < b < bed for a, b in bounds), (
            printer,
            mesh,
            bounds,
        )
    print(printer, mesh.stem, data["grams"], flush=True)
    return printer, mesh.stem, data


if __name__ == "__main__":
    dry_slice.WORK = OUT.parents[2] / ".tmp/r09/slices"
    meshes = sorted(OUT.glob("0[1-7]-*.stl"))
    meshes = [p for p in meshes if "saddle" not in p.stem]
    assert len(meshes) == 7
    results = {"u1": {}, "mini": {}}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for printer, name, data in pool.map(
            run, ((p, m) for m in meshes for p in results)
        ):
            results[printer][name] = data
    (OUT / "slices.json").write_text(json.dumps(results, indent=2) + "\n")
