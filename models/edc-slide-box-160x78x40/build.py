"""160 x 78 x 40 mm internal EDC box; private source-preserving adaptation."""

import argparse
import importlib.util
import json
from pathlib import Path
import numpy as np
import manifold3d as mf
import trimesh
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = Path(__file__).resolve().parent
HELPER = HERE.parent / "poker-deck-box" / "build.py"
spec = importlib.util.spec_from_file_location("original_box_helpers", HELPER)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)


def render_view(solids, dimensions):
    """Orthographic triangle rasterizer: hidden faces cannot show through the lid."""
    from PIL import Image

    width, height = 1200, 1000
    rgb = np.full((height, width, 3), [244, 245, 243], dtype=np.uint8)
    depth = np.full((height, width), -np.inf)
    az, el = np.radians([-58, 35])
    view = np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)])
    right = np.array([-np.sin(az), np.cos(az), 0])
    up = np.cross(view, right)
    basis = np.stack((right, up, view), axis=1)
    light = np.array([-0.3, -0.4, 0.85])
    light /= np.linalg.norm(light)
    length, span, cavity_depth = dimensions
    corners = np.array(
        [
            [x, y, z]
            for x in [-span / 2 - 3.4, span / 2 + 3.4]
            for y in [-length / 2 - 3.4, length / 2 + 3.4]
            for z in [-7, cavity_depth - 3]
        ]
    )
    projected_corners = corners @ basis
    center = (projected_corners.max(axis=0) + projected_corners.min(axis=0)) / 2
    extent = np.ptp(projected_corners, axis=0)
    scale = min(width * 0.85 / extent[0], height * 0.85 / extent[1])
    for g, color in solids:
        mesh = original.mesh(g)
        vertices = mesh.vertices.copy()
        projected = vertices @ basis - center
        projected[:, 0] = width / 2 + projected[:, 0] * scale
        projected[:, 1] = height / 2 - projected[:, 1] * scale
        for face, normal in zip(mesh.faces, mesh.face_normals):
            if normal @ view <= 0:
                continue
            t = projected[face]
            x0 = max(0, int(np.floor(t[:, 0].min())))
            x1 = min(width - 1, int(np.ceil(t[:, 0].max())))
            y0 = max(0, int(np.floor(t[:, 1].min())))
            y1 = min(height - 1, int(np.ceil(t[:, 1].max())))
            if x1 < x0 or y1 < y0:
                continue
            xx, yy = np.meshgrid(
                np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5
            )
            den = (t[1, 1] - t[2, 1]) * (t[0, 0] - t[2, 0]) + (t[2, 0] - t[1, 0]) * (
                t[0, 1] - t[2, 1]
            )
            if abs(den) < 1e-10:
                continue
            a = (
                (t[1, 1] - t[2, 1]) * (xx - t[2, 0])
                + (t[2, 0] - t[1, 0]) * (yy - t[2, 1])
            ) / den
            b = (
                (t[2, 1] - t[0, 1]) * (xx - t[2, 0])
                + (t[0, 0] - t[2, 0]) * (yy - t[2, 1])
            ) / den
            c = 1 - a - b
            z = a * t[0, 2] + b * t[1, 2] + c * t[2, 2]
            target = depth[y0 : y1 + 1, x0 : x1 + 1]
            mask = (a >= -1e-7) & (b >= -1e-7) & (c >= -1e-7) & (z > target)
            target[mask] = z[mask]
            shade = 0.55 + 0.45 * max(float(normal @ light), 0)
            rgb[y0 : y1 + 1, x0 : x1 + 1][mask] = np.array(to_rgb(color)) * 255 * shade
    return np.asarray(Image.fromarray(rgb).resize((600, 500), Image.Resampling.LANCZOS))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--length", type=float, default=160)
    ap.add_argument("--width", type=float, default=78)
    ap.add_argument("--depth", type=float, default=40)
    ap.add_argument("--source", type=Path, default=original.SOURCE)
    ap.add_argument("--out", type=Path, default=HERE)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    b, l = original.read_source(a.source)
    closed = l.rotate((180, 0, 0)).translate((0, 0, 5))
    baseline = {
        "body_volume_mm3": b.volume(),
        "lid_volume_mm3": l.volume(),
        "closed_contact_mm3": (b ^ closed).volume(),
        "slide_peak_contact_mm3": max(
            (b ^ closed.translate((0, float(t), 0))).volume()
            for t in np.arange(0, 66, 0.5)
        ),
    }
    for axis, delta in [(0, a.width - 35), (1, a.length - 56)]:
        b = original.extend(b, axis, -1, 1, delta, True)
        l = original.extend(l, axis, -1, 1, delta, True)
    b = original.extend(b, 2, -2.9, -2.8, a.depth - 12)
    closed = l.rotate((180, 0, 0)).translate((0, 0, 5 + a.depth - 12))
    peak = max(
        (b ^ closed.translate((0, float(t), 0))).volume()
        for t in np.arange(0, a.length + 10, 0.5)
    )
    assert peak <= baseline["slide_peak_contact_mm3"] + 0.01
    # Dimensional sections through the central cavity, away from the retained floor fillets.
    polygons = b.slice(0).to_polygons()
    holes = [
        p
        for p in polygons
        if abs(np.ptp(p[:, 0]) - a.width) < 0.01
        and abs(np.ptp(p[:, 1]) - a.length) < 0.01
    ]
    assert len(holes) == 1, "Nominal cavity width/length not found in section"
    parts = {}
    checks = {}
    for name, g in [("body", b), ("lid", l)]:
        assert g.status() == mf.Error.NoError
        m = original.mesh(g)
        m.apply_translation((0, 0, -m.bounds[0, 2]))
        path = a.out / f"edc-slide-box-{name}.stl"
        path.write_text(trimesh.exchange.stl.export_stl_ascii(m))
        reloaded = trimesh.load(path, force="mesh")
        assert (
            reloaded.is_watertight
            and reloaded.is_winding_consistent
            and reloaded.volume > 0
        )
        placed = reloaded.copy()
        placed.apply_translation((90, 90, 0))
        assert np.all(placed.bounds[0] >= 0) and np.all(placed.bounds[1] <= 180)
        out = a.out / f"edc-slide-box-{name}-mini.3mf"
        original.three_mf(
            out, {f"EDC {a.length:g}x{a.width:g}x{a.depth:g} - {name}": placed}
        )
        # Correct the generic inherited archive title, retaining the geometry writer.
        import zipfile

        with zipfile.ZipFile(out) as z:
            archive = {n: z.read(n) for n in z.namelist()}
        archive["3D/3dmodel.model"] = archive["3D/3dmodel.model"].replace(
            b"Poker deck tuck-box case - no logo",
            b"EDC sliding box - depth preview, no logo",
        )
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for n, data in archive.items():
                z.writestr(n, data)
        parts[name] = reloaded
        checks[name] = {
            "extents_xyz_mm": reloaded.extents.tolist(),
            "plate_bounds_mm": placed.bounds.tolist(),
            "watertight": True,
            "volume_mm3": reloaded.volume,
        }
    report = {
        "internal_LWH_mm": [a.length, a.width, a.depth],
        "closed_external_LWH_mm": [a.length + 6.8, a.width + 6.8, a.depth + 4],
        "nominal_rectangular_capacity_ml": a.length * a.width * a.depth / 1000,
        "baseline": baseline,
        "closed_contact_mm3": (b ^ closed).volume(),
        "slide_peak_contact_mm3": peak,
        "slide_sample_step_mm": 0.5,
        "parts": checks,
        "phone_case_fit_verified": False,
        "physical_fit_tested": False,
        "sliced": False,
        "source": str(a.source),
        "helper": str(HELPER),
    }
    (a.out / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    fig = plt.figure(figsize=(13, 7), facecolor="#f4f5f3")
    for index, title, solids in [
        (1, f"OPEN - {a.depth:g} mm internal depth", [(b, "#4d9e88")]),
        (
            2,
            f"CLOSED - {a.depth+4:g} mm outside height",
            [(b, "#4d9e88"), (closed, "#536974")],
        ),
    ]:
        ax = fig.add_subplot(1, 2, index)
        ax.imshow(render_view(solids, (a.length, a.width, a.depth)))
        ax.set_axis_off()
        ax.set_title(title, fontsize=12, pad=0)
    fig.suptitle(
        f"EDC sliding box | {a.length:g} × {a.width:g} × {a.depth:g} mm inside",
        fontsize=20,
        y=0.94,
    )
    fig.text(
        0.5,
        0.12,
        f"Outside: {a.length+6.8:g} × {a.width+6.8:g} × {a.depth+4:g} mm closed  •  Approx. {a.length*a.width*a.depth/1000000:.2f} L rectangular envelope",
        ha="center",
        fontsize=12,
    )
    fig.text(
        0.5,
        0.07,
        "Original rails, detents, edge rounding and grip retained. No logo. Case fit not yet measured.",
        ha="center",
        fontsize=10,
        color="#4c5357",
    )
    fig.savefig(a.out / "preview.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
