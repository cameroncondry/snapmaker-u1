"""Benchmark all unique output meshes. Byte-identical controls reuse baseline slices."""

import hashlib
import json
import math
import re
import shutil
from pathlib import Path

from dry_slice import slice_part

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "revision-08"


def sha(path):
    return hashlib.sha256(path.read_bytes()).digest()


def inspect_gcode(path):
    text = path.read_text()
    grams = float(
        re.search(
            r"(?:total filament weight \[g\] : |total filament used \[g\] = )([\d.]+)",
            text,
        )[1]
    )
    estimate = re.search(
        r"(?:total estimated time: |estimated printing time \(normal mode\) = )([^\n]+)",
        text,
    )[1]
    seconds = sum(
        int(n) * {"h": 3600, "m": 60, "s": 1}[unit]
        for n, unit in re.findall(r"(\d+)([hms])", estimate)
    )
    height = float(re.search(r"max_z_height: ([\d.]+)", text)[1])
    feature = ""
    point = [0.0, 0.0]
    brim = []
    bridge = 0.0
    features = set()
    previous, roads = [], []
    bridge_witness = None
    layer_z = 0.0
    inspect_crossings = "mini" in path.parts and "03A-post-side-U1" in path.parts
    for line in text.splitlines():
        if line.startswith(("; Z_HEIGHT:", ";Z:")):
            previous, roads = roads, []
            layer_z = float(line.partition(":")[2])
        if line.startswith(("; FEATURE:", ";TYPE:")):
            feature = line.partition(":")[2].strip()
            features.add(feature)
        if line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
            values = {
                m[0]: float(m[1:])
                for m in line.split(";")[0].split()[1:]
                if re.fullmatch(r"[XYE]-?[\d.]+", m)
            }
            new = [values.get(c, v) for c, v in zip("XY", point)]
            if values.get("E", 0) > 0 and new != point:
                if inspect_crossings and line.startswith("G1 "):
                    roads.append((point, new))
                if feature == "Bridge" and math.dist(point, new) > bridge:
                    bridge = math.dist(point, new)
                    bridge_witness = (point, new, previous, layer_z)
                if feature == "Brim":
                    brim.extend([point, new])
            point = new
    assert not any(f.lower().startswith("support") for f in features)
    bounds = (
        [[round(min(axis), 2), round(max(axis), 2)] for axis in zip(*brim)]
        if brim
        else None
    )
    registration = {}
    if inspect_crossings and bridge_witness:
        a, b, under, z = bridge_witness
        dx, dy = b[0] - a[0], b[1] - a[1]
        hits = []
        for c, d in under:
            ux, uy = d[0] - c[0], d[1] - c[1]
            det = dx * uy - dy * ux
            if abs(det) < 1e-8:
                continue
            vx, vy = c[0] - a[0], c[1] - a[1]
            t = (vx * uy - vy * ux) / det
            u = (vx * dy - vy * dx) / det
            if 0 <= t <= 1 and 0 <= u <= 1:
                hits.append(round(t * bridge, 3))
        stops = sorted(set([0, *hits, bridge]))
        registration = {
            "layer_z_mm": z,
            "previous_layer_straight_road_crossings": len(set(hits)),
            "longest_interval_between_crossings_or_endpoints_mm": round(
                max(y - x for x, y in zip(stops, stops[1:])), 2
            ),
        }
    return dict(
        grams=grams,
        seconds=seconds,
        height_mm=height,
        generated_support=False,
        max_bridge_tagged_move_chord_mm=round(bridge, 2),
        brim_centrelines_xy_mm=bounds,
        longest_bridge_tagged_move_spot_check=registration or None,
    )


def benchmark():
    result = {}
    for printer in ("u1", "mini"):
        records = {}
        finished = {}
        for folder in (BASE, *sorted(HERE.glob("0*-*"))):
            kit = {}
            for mesh in sorted(folder.glob("0[123]*.stl")):
                ref = BASE / mesh.name
                source = ref if sha(mesh) == sha(ref) else mesh
                diagonal = printer == "mini" and source.stem.startswith("03A")
                brim = source.stem.startswith(("03A", "02A", "02B"))
                if source not in finished:
                    finished[source] = slice_part(printer, source, brim, diagonal)
                job = finished[source]
                if source == ref and folder != BASE:
                    kit[mesh.stem] = records[BASE.name][mesh.stem]
                else:
                    data = inspect_gcode(job)
                    if diagonal:
                        for lo, hi in data["brim_centrelines_xy_mm"]:
                            assert 0 < lo < hi < 180 and hi - lo > 135, (job, lo, hi)
                    kit[mesh.stem] = data
                if diagonal and folder != BASE:
                    shutil.copyfile(
                        job.parent / "diagonal.stl", folder / "mini-diagonal-post.stl"
                    )
            records[folder.name] = kit
        result[printer] = records
    (HERE / "slices.json").write_text(json.dumps(result, indent=2) + "\n")
    for printer, kits in result.items():
        for name, kit in kits.items():
            parts = [v for k, v in kit.items() if k.startswith("03")]
            print(
                printer,
                name,
                round(sum(p["grams"] for p in parts), 2),
                sum(p["seconds"] for p in parts),
            )


if __name__ == "__main__":
    benchmark()
