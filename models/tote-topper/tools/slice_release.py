"""Measure production parts offline with installed profiles. No printer connection."""

import concurrent.futures, json, re, sys
from pathlib import Path
import dry_slice


def measure(task):
    printer, mesh = task
    is_leg = mesh.stem.startswith("leg-")
    diagonal = printer == "mini" and is_leg
    path = dry_slice.slice_part(printer, mesh, is_leg, diagonal)
    data = path.read_text()
    grams = float(
        re.search(
            r"(?:total filament weight \[g\] : |total filament used \[g\] = )([\d.]+)",
            data,
        )[1]
    )
    height = float(re.search(r"max_z_height: ([\d.]+)", data)[1])
    features = set(re.findall(r"^;\s*(?:FEATURE|TYPE):\s*([^\n]+)", data, re.M))
    assert not any(f.lower().startswith("support") for f in features), mesh
    return printer + "/" + mesh.stem, dict(
        grams=grams, height_mm=height, features=sorted(features)
    )


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    files = sorted(
        p
        for p in folder.glob("*/*.stl")
        if not any(k in p.stem for k in ("mini-diagonal", "-mini"))
    )
    jobs = [("u1", p) for p in files] + [
        ("mini", p)
        for p in files
        if folder.name == "v2"
        and (
            p.stem.startswith(("leg-", "gauge-", "pin-interference-", "pin-perfect"))
            or p.stem == "key-snug"
        )
    ]
    dry_slice.WORK = dry_slice.ROOT / ".tmp/tote-release/slice" / folder.name
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        report = dict(pool.map(measure, jobs))
    report_dir = folder / "validation" if folder.name == "v2" else folder
    (report_dir / "slices.json").write_text(json.dumps(report, indent=2) + "\n")
