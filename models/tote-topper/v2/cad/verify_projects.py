"""Reopen the delivery 3MFs with the local slicer CLIs and check emitted plates."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import json, re, subprocess, tempfile
from projects import OUT, dry_slice


def read_plate(node, key):
    return node.find(f"metadata[@key='{key}']").get("value")


def check(printer):
    mini = printer == "mini"
    app = (dry_slice.MINI if mini else dry_slice.U1)[0]
    label = "A1 Mini 0.2 mm" if mini else "U1"
    project = OUT / f"Tote Topper V2 - {label}.3mf"
    scratch = OUT.parents[2] / ".tmp/tote-release/project-check"
    scratch.mkdir(parents=True, exist_ok=True)
    job = Path(tempfile.mkdtemp(prefix=printer + "-", dir=scratch))
    with ZipFile(project) as package:
        assert package.testzip() is None
        config = ET.fromstring(package.read("Metadata/model_settings.config"))
    parts = {o.get("id"): read_plate(o, "name") for o in config.findall("object")}
    meshes = json.loads((OUT / "validation" / "mesh-checks.json").read_text())
    heights = {n.split("/")[-1]: m["size_mm"][2] for n, m in meshes.items()}
    cmd = [
        str(Path("/Applications") / (app + ".app") / "Contents/MacOS" / app),
        "--datadir",
        str(job / "user"),
        "--orient",
        "0",
        "--arrange",
        "0",
        "--slice",
        "0",
        "--outputdir",
        str(job),
        str(project),
    ]
    with (job / "slice.log").open("w") as log:
        subprocess.run(
            cmd, cwd=job, stdout=log, stderr=subprocess.STDOUT, timeout=240, check=True
        )
    plates = config.findall("plate")
    assert len(plates) == len(list(job.glob("*.gcode"))) == 10
    result = {}
    for i, p in enumerate(plates, 1):
        name = read_plate(p, "plater_name")
        assert int(read_plate(p, "plater_id")) == i and not name[0].isdigit()
        names = [
            parts[read_plate(obj, "object_id")] for obj in p.findall("model_instance")
        ]
        if i == 9:
            assert name == "Cardboard fit" and names == ["gauge-cardboard"]
        if i == 10:
            assert name == "Hardware fit" and sorted(names) == sorted(
                ["pin-snug", "pin-snug-095", "key-snug", "pin-pusher"]
            )
        if i < 10:
            assert "pin-pusher" not in names
        data = (job / f"plate_{i}.gcode").read_text()
        z = float(re.search(r"max_z_height: ([\d.]+)", data)[1])
        assert abs(z - max(heights[n] for n in names)) < 0.15
        if mini and len(names) > 1:
            zs = [
                float(v)
                for v in re.search(r"; object max height: (.+)", data)[1]
                .strip()
                .split(",")
            ]
            assert len(zs) == len(names) and all(
                abs(a - b) < 0.15
                for a, b in zip(sorted(zs), sorted(heights[n] for n in names))
            )
        elif not mini:
            objects = set(
                re.findall(r"^; printing object (.*?) id:(\d+) copy (\d+)", data, re.M)
            )
            assert sorted(n for n, _, _ in objects) == sorted(names)
        types = set(re.findall(r"^;\s*(?:FEATURE|TYPE):\s*([^\n]+)", data, re.M))
        assert not any(t.lower().startswith("support") for t in types)
        brim = any("brim" in t.lower() for t in types)
        if any(n.startswith("leg-") for n in names):
            assert brim
        result[name] = dict(objects=names, printed_height_mm=z, brim=brim)
    return label, result


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        result = dict(pool.map(check, ("mini", "u1")))
    (OUT / "validation" / "project-checks.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
