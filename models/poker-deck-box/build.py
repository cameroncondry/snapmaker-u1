"""Private adaptation of the user's existing sliding box. Dimensions in mm."""

import argparse
import json
from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET
import numpy as np
import manifold3d as mf
import trimesh
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

SOURCE = Path.home() / "Downloads/3d-printing/prepared-projects/u1-edc-slide-box.3mf"
NS = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"


def read_source(path):
    parts = {}
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if "sliding-lid-box-56-35-12-3" not in name:
                continue
            for obj in ET.fromstring(archive.read(name)).findall(".//{*}object"):
                vertices = np.array(
                    [
                        [float(v.get(a)) for a in ("x", "y", "z")]
                        for v in obj.findall(".//{*}vertex")
                    ]
                )
                faces = np.array(
                    [
                        [int(t.get(a)) for a in ("v1", "v2", "v3")]
                        for t in obj.findall(".//{*}triangle")
                    ],
                    dtype=np.uint64,
                )
                parts[obj.get("id")] = mf.Manifold(mf.Mesh64(vertices, faces))
        root = ET.fromstring(archive.read("3D/3dmodel.model"))
        lid = parts["7"]
        for obj in root.findall(".//{*}object"):
            if obj.get("id") == "10":
                for component in obj.findall(".//{*}component"):
                    if component.get("objectid") == "9":
                        transform = (
                            np.array(
                                [float(v) for v in component.get("transform").split()]
                            )
                            .reshape(4, 3)
                            .T
                        )
                        lid -= parts["9"].transform(transform)
    return parts["3"], lid


def extend(g, axis, low, high, delta, centered=False):
    direction = np.eye(3)[axis]
    lower = g.trim_by_plane(-direction, -low - 0.02)
    upper = g.trim_by_plane(direction, high - 0.02)
    middle = g.trim_by_plane(direction, low).trim_by_plane(-direction, -high)
    scale = np.ones(3)
    scale[axis] += delta / (high - low)
    if scale[axis] <= 0:
        raise ValueError("Requested size is too small for this source adaptation")
    middle = middle.translate(-direction * low).scale(scale).translate(direction * low)
    result = mf.Manifold.batch_boolean(
        [lower, middle, upper.translate(direction * delta)], mf.OpType.Add
    )
    return result.translate(-direction * delta / 2) if centered else result


def mesh(g):
    m = g.simplify(0.002).to_mesh64()
    return trimesh.Trimesh(
        np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=True
    )


def three_mf(path, meshes):
    ET.register_namespace("", NS)
    root = ET.Element(
        "{" + NS + "}model",
        {"unit": "millimeter", "{http://www.w3.org/XML/1998/namespace}lang": "en-US"},
    )
    ET.SubElement(root, "{" + NS + "}metadata", {"name": "Title"}).text = (
        "Poker deck tuck-box case - no logo"
    )
    resources = ET.SubElement(root, "{" + NS + "}resources")
    build = ET.SubElement(root, "{" + NS + "}build")
    for i, (name, m) in enumerate(meshes.items(), 1):
        obj = ET.SubElement(
            resources,
            "{" + NS + "}object",
            {"id": str(i), "type": "model", "name": name},
        )
        me = ET.SubElement(obj, "{" + NS + "}mesh")
        vs = ET.SubElement(me, "{" + NS + "}vertices")
        ts = ET.SubElement(me, "{" + NS + "}triangles")
        for v in m.vertices:
            ET.SubElement(
                vs,
                "{" + NS + "}vertex",
                dict(zip(("x", "y", "z"), map(lambda x: f"{x:.7f}", v))),
            )
        for t in m.faces:
            ET.SubElement(
                ts, "{" + NS + "}triangle", dict(zip(("v1", "v2", "v3"), map(str, t)))
            )
        ET.SubElement(build, "{" + NS + "}item", {"objectid": str(i)})
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(
            "3D/3dmodel.model",
            ET.tostring(root, encoding="utf-8", xml_declaration=True),
        )
        z.writestr(
            "[Content_Types].xml",
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
        )
        z.writestr(
            "_rels/.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=SOURCE)
    ap.add_argument("--length", type=float, default=94)
    ap.add_argument("--width", type=float, default=68)
    ap.add_argument("--depth", type=float, default=19.5)
    ap.add_argument("--out", type=Path, default=Path(__file__).parent)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    body, lid = read_source(a.source)
    baseline = {
        "body_volume": body.volume(),
        "lid_volume": lid.volume(),
        "closed_intersection_mm3": (
            body ^ lid.rotate((180, 0, 0)).translate((0, 0, 5))
        ).volume(),
    }
    baseline["slide_peak_mm3"] = max(
        (body ^ lid.rotate((180, 0, 0)).translate((0, float(d), 5))).volume()
        for d in np.arange(0, 66, 0.5)
    )
    for axis, delta in [(0, a.width - 35), (1, a.length - 56)]:
        body = extend(body, axis, -1, 1, delta, True)
        lid = extend(lid, axis, -1, 1, delta, True)
    body = extend(body, 2, -2.9, -2.8, a.depth - 12)
    closed_lid = lid.rotate((180, 0, 0)).translate((0, 0, 5 + a.depth - 12))
    # Rectangular, sharp-cornered gauge is more conservative than the actual tuck box.
    gauge = mf.Manifold.cube((66.94, 92.94, 17.94)).translate(
        (-66.94 / 2, -92.94 / 2, -4.0)
    )
    intrusion = (body ^ gauge).volume() + (closed_lid ^ gauge).volume()
    removal_peak = max(
        (body ^ gauge.translate((0, 0, float(z)))).volume()
        for z in np.arange(0, a.depth + 3, 0.5)
    )
    sweep = []
    for travel in np.arange(0, a.length + 10, 0.5):
        sweep.append((body ^ closed_lid.translate((0, travel, 0))).volume())
    # Original opening is toward +Y after flipping the lid about X.
    for name, g in [("body", body), ("lid", lid)]:
        assert g.status() == mf.Error.NoError
        m = mesh(g)
        m.apply_translation((0, 0, -m.bounds[0, 2]))
        (a.out / f"poker-deck-box-{name}.stl").write_text(
            trimesh.exchange.stl.export_stl_ascii(m)
        )
    bm = trimesh.load(a.out / "poker-deck-box-body.stl", force="mesh")
    lm = trimesh.load(a.out / "poker-deck-box-lid.stl", force="mesh")
    for m in (bm, lm):
        assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    bm.apply_translation((48, 90, 0))
    lm.apply_translation((132, 90, 0))
    three_mf(
        a.out / "poker-deck-box-mini-layout.3mf",
        {"Poker deck - body": bm, "Poker deck - lid": lm},
    )
    bounds = np.array(
        [np.minimum(bm.bounds[0], lm.bounds[0]), np.maximum(bm.bounds[1], lm.bounds[1])]
    )
    assert np.all(bounds[0] >= -1e-6) and np.all(bounds[1] < 180)
    report = {
        "source": str(a.source),
        "baseline": baseline,
        "deck_mm_LWH": [92.94, 66.94, 17.94],
        "nominal_cavity_mm_LWH": [a.length, a.width, a.depth],
        "deck_bottom_above_floor_mm": 1.0,
        "deck_intersection_mm3": intrusion,
        "deck_removal_peak_intersection_mm3": removal_peak,
        "closed_intersection_mm3": (body ^ closed_lid).volume(),
        "slide_sweep_peak_intersection_mm3": max(sweep),
        "slide_sweep_step_mm": 0.5,
        "body_extents_mm": bm.extents.tolist(),
        "lid_extents_mm": lm.extents.tolist(),
        "plate_bounds_mm": bounds.tolist(),
        "watertight": True,
        "physical_fit_tested": False,
        "sliced": False,
    }
    (a.out / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    fig = plt.figure(figsize=(12, 7))
    ax = fig.add_subplot(111, projection="3d")
    for m, c in [(bm, "#52a987"), (lm, "#e5a44e")]:
        ax.add_collection3d(Poly3DCollection(m.triangles, facecolors=c, shade=True))
    ax.set(xlim=(0, 180), ylim=(25, 155), zlim=(0, 50))
    ax.set_box_aspect((180, 130, 50))
    ax.view_init(45, -65)
    ax.set_axis_off()
    fig.suptitle("Poker deck box - original sliding design, no logo", fontsize=16)
    fig.text(
        0.5,
        0.06,
        f"For 92.94 × 66.94 × 17.94 mm tuck box | Cavity {a.length:g} × {a.width:g} × {a.depth:g} mm",
        ha="center",
    )
    fig.savefig(a.out / "preview.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(json.dumps(report, indent=2))
    assert abs(removal_peak) < 0.01
    assert abs(intrusion) < 0.01, "The measured deck interferes with the case"
    assert (
        max(sweep) < baseline["slide_peak_mm3"] + 0.01
    ), "Sliding interference exceeds the original detents"


if __name__ == "__main__":
    main()
