"""Slice one object offline. All generated configurations and G-code stay in scratch."""

import argparse
import json
import subprocess
import math
import re
import struct
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / ".tmp/skill-trials/slices"
MINI = (
    "BambuStudio",
    "BBL",
    "Bambu Lab A1 mini 0.2 nozzle",
    "0.12mm Draft @BBL A1M 0.2 nozzle",
    "Bambu PETG HF @BBL A1M 0.2 nozzle",
)
U1 = (
    "OrcaSlicer",
    "Snapmaker",
    "Snapmaker U1 (0.4 nozzle)",
    "0.20 Quality @Snapmaker U1 (0.4 nozzle)",
    "Snapmaker PETG @U1",
)


def flattened(folder, name):
    data = json.loads((folder / f"{name}.json").read_text())
    parent = data.pop("inherits", None)
    return (flattened(folder, parent) if parent else {}) | data


def slice_part(printer, mesh, brim, rotate):
    # A desktop CLI can occasionally stall before writing its first layer.
    # A fresh datadir prevents a retry from reading an earlier partial result.
    try:
        return _slice_once(printer, mesh, brim, rotate)
    except subprocess.TimeoutExpired:
        return _slice_once(printer, mesh, brim, rotate)


def _slice_once(printer, mesh, brim, rotate):
    app, vendor, machine, process, filament = MINI if printer == "mini" else U1
    contents = Path("/Applications") / (app + ".app") / "Contents"
    profiles = contents / "Resources/profiles" / vendor
    job = WORK / printer / mesh.parent.name / mesh.stem
    job.mkdir(parents=True, exist_ok=True)
    job = Path(tempfile.mkdtemp(prefix="run-", dir=job))
    config = {}
    for kind, name in (
        ("machine", machine),
        ("process", process),
        ("filament", filament),
    ):
        data = flattened(profiles / kind, name)
        if printer == "mini" and kind == "filament":
            saved = (
                ROOT.parent
                / "calibration/results/2026-11-05-petg-hf-black-a1m-0.2mm/BBL PETG HF 02 - CM.json"
            )
            overrides = json.loads(saved.read_text())
            for key in overrides.keys() & data.keys():
                if key not in {
                    "inherits",
                    "name",
                    "from",
                    "setting_id",
                    "version",
                    "filament_settings_id",
                }:
                    data[key] = overrides[key]
        if kind == "process":
            data.update(
                enable_support="0",
                brim_type="outer_only" if brim else "no_brim",
                brim_width="5" if brim else "0",
                skirt_loops="0",
                curr_bed_type=(
                    "Textured PEI Plate" if printer == "mini" else "High Temp Plate"
                ),
            )
        config[kind] = job / (kind + ".json")
        config[kind].write_text(json.dumps(data))
    # Center V2 U1 meshes explicitly so layer witnesses use the CAD XY axes.
    center_on_bed = rotate or (printer == "u1" and "v2" in mesh.parts)
    cmd = [
        str(contents / "MacOS" / app),
        "--datadir",
        str(job / "user"),
        "--load-settings",
        f"{config['machine']};{config['process']}",
        "--load-filaments",
        str(config["filament"]),
        "--orient",
        "0",
        "--arrange",
        "0" if center_on_bed else "1",
    ]
    if printer == "mini":
        cmd.extend(["--curr-bed-type", "Textured PEI Plate"])
    # Rotate actual mesh coordinates. The Bambu CLI rotate option shifted half
    # the leg below Z0 despite returning success. Check emitted height below.
    raw = mesh.read_bytes()
    bounds_z = []
    rotated = bytearray(raw[:84])
    for row in struct.iter_unpack("<12fH", raw[84:]):
        v = list(row)
        for i in (0, 3, 6, 9):
            x, y = v[i : i + 2]
            v[i : i + 2] = [(x - y) / math.sqrt(2), (x + y) / math.sqrt(2)]
            if i:
                bounds_z.append(v[i + 2])
        if rotate:
            rotated.extend(struct.pack("<12fH", *v))
    if center_on_bed:
        rows = list(struct.iter_unpack("<12fH", (rotated if rotate else raw)[84:]))
        xy = [(row[j], row[j + 1]) for row in rows for j in (3, 6, 9)]
        center = 90 if printer == "mini" else 135
        offset = [center - (min(axis) + max(axis)) / 2 for axis in zip(*xy)]
        rotated = bytearray(raw[:84])
        for row in rows:
            v = list(row)
            for j in (3, 6, 9):
                v[j] += offset[0]
                v[j + 1] += offset[1]
            rotated.extend(struct.pack("<12fH", *v))
        mesh = job / (mesh.stem + "-placed.stl")
        mesh.write_bytes(rotated)
    cmd.extend(["--slice", "1", "--outputdir", str(job), str(mesh.resolve())])
    with (job / "slice.log").open("w") as log:
        result = subprocess.run(
            cmd, stdout=log, stderr=subprocess.STDOUT, cwd=job, timeout=120
        )
    outputs = list(job.rglob("*.gcode"))
    if result.returncode or not outputs:
        raise RuntimeError(f"Slice failed ({result.returncode}): {job/'slice.log'}")
    with outputs[0].open() as stream:
        header = stream.read(8192)
    height = float(re.search(r"max_z_height: ([0-9.]+)", header)[1])
    if abs(height - (max(bounds_z) - min(bounds_z))) > 0.21:
        raise ValueError(f"Incomplete slice at {height} mm: {mesh}")
    return outputs[0]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("printer", choices=["mini", "u1"])
    parser.add_argument("mesh", type=Path)
    parser.add_argument("--brim", action="store_true")
    parser.add_argument("--rotate", action="store_true")
    args = parser.parse_args()
    print(slice_part(args.printer, args.mesh, args.brim, args.rotate))
