"""Check actual material, interfaces, service motion, reversibility and export geometry."""

from itertools import combinations
from math import sqrt, isclose
import json
import numpy as np
import trimesh
import cadquery as cq
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from build import OUT, WORK, assembly
import geometry as g


def vol(p):
    return sum(s.Volume() for s in p.solids().vals())


def overlap(a, b):
    return vol(a.intersect(b))


def box(x, y, z, at):
    return cq.Workplane("XY").box(x, y, z).translate(at)


def compress(pin, angle=1.10):
    # Piecewise rigid witness for the motion envelope, not a force calculation.
    root = -13.6
    p = pin.translate((0, 0, -g.SLAB / 2))
    front = p.intersect(box(20, 12, 6, (root - 10, 0, 0)))
    fingers = []
    for sign in (-1, 1):
        f = p.intersect(box(40, 8, 6, (root + 20, sign * 4, 0)))
        fingers.append(
            f.rotate((root, sign * 1.4, 0), (root, sign * 1.4, 1), -sign * angle)
        )
    assert overlap(*fingers) < 1e-5
    return front.union(fingers[0]).union(fingers[1])


def pins(housing, insert, pin, z, angle=1.10):
    p = pin.translate((0, 0, -g.SLAB / 2))

    def pose(shape, d):
        return g.frame(shape.translate((d, 0, 0)), z)

    assert overlap(housing, pose(p, 0)) + overlap(insert, pose(p, 0)) < 1e-5
    assert overlap(insert, pose(p, -4)) > 0.01
    assert overlap(housing, pose(p, 0.4)) > 0.02
    assert overlap(insert.translate((0, 0, 1.2)), pose(p, 0)) > 0.2
    assert overlap(housing.translate((0, 0, 1.2)), pose(p, 0)) > 0.2
    moving = compress(pin, angle)
    for d in (0, 1, 2, 3, 4, 5, 7, 8, 10, 12, 15, 19, 24, 30, 36):
        pos = pose(moving, -d)
        assert overlap(insert, pos) + overlap(housing, pos) < 1e-5, ("compressed", z, d)
    # Entire straight approach and 16 mm push, including the broad handle.
    tip = 17.15
    for start, end, w in (
        (tip - 16, tip + 27, g.TOOL_W),
        (tip - 16 + 22, tip + 58, 13),
    ):
        service = pose(box(end - start, w, 3, ((start + end) / 2, 0, 0)), 0)
        assert overlap(housing, service) + overlap(insert, service) < 1e-5, (
            "service",
            z,
        )
    tool = g.pusher().translate((tip - 0.01, 0, -1.5))
    for side in (-1, 1):
        assert overlap(p.intersect(box(40, 8, 6, (0, side * 4, 0))), tool) / 0.01 > 2


def packages():
    count = 0
    for f in (OUT / "parts").glob("*.stl"):
        m = trimesh.load_mesh(f)
        assert len(m.split()) == 1 and m.is_volume and abs(m.bounds[0, 2]) < 0.001, f
        with ZipFile(f.with_suffix(".3mf")) as pkg:
            xml = ET.fromstring(pkg.read("3D/3dmodel.model"))
        assert xml.get("unit") == "millimeter" and len(xml.findall(".//{*}item")) == 1
        v = np.array(
            [[float(i.get(k)) for k in "xyz"] for i in xml.findall(".//{*}vertex")]
        )
        t = np.array(
            [
                [int(i.get(k)) for k in ("v1", "v2", "v3")]
                for i in xml.findall(".//{*}triangle")
            ]
        )
        assert np.array_equal(t, m.faces) and np.allclose(
            v - v.min(axis=0), m.vertices - m.bounds[0]
        )
        if f.stem.endswith("mini"):
            assert max(m.extents[:2]) + 10 < 180
        else:
            p = cq.importers.importStep(str(WORK / "v2-steps" / (f.stem + ".step")))
            b = p.val().BoundingBox()
            assert np.allclose(m.extents, [b.xlen, b.ylen, b.zlen], atol=0.04)
            assert isclose(m.volume, vol(p), rel_tol=0.0003)
        count += 1
    assert count == 19
    return count


def slot_width(mesh, center, axis):
    """Measure between the nearest two mesh faces intersected by a lateral line."""
    normal = mesh.face_normals
    denom = normal @ axis
    mask = np.abs(denom) > 1e-8
    triangles = mesh.triangles[mask]
    distance = (
        np.einsum("ij,ij->i", triangles[:, 0] - center, normal[mask]) / denom[mask]
    )
    hits = center + distance[:, None] * axis
    inside = (trimesh.triangles.points_to_barycentric(triangles, hits) >= -1e-7).all(
        axis=1
    )
    t = distance[inside]
    return round(float(t[t > 0].min() - t[t < 0].max()), 4)


def check_exported_slots():
    parts = OUT / "parts"
    gauge = trimesh.load_mesh(parts / "gauge-cardboard.stl")
    result = {}
    # Undo the delivered bed placement so probes use the assembly datums.
    spin = trimesh.transformations.rotation_matrix
    bed = np.eye(4)
    bed[2, 3] = g.POST / 2
    bed = bed @ spin(-np.pi / 2, [0, 1, 0]) @ spin(-np.pi / 4, [0, 0, 1])
    for x, (family, (stock, width)) in zip((-6, 6), g.PANELS.items()):
        values = {
            "gauge": [slot_width(gauge, np.array([x, 3.3, 2.5]), np.array([1, 0, 0]))]
        }
        for name in ("leg-" + family, "leg-" + family + "-mini", "foot-low-" + family):
            mesh = trimesh.load_mesh(parts / (name + ".stl"))
            zs = (g.SLAB + 1, g.GROUP - 1)
            if name.startswith("leg-"):
                placement = (
                    spin(np.pi / 4, [0, 0, 1]) @ bed if name.endswith("mini") else bed
                )
                mesh.apply_transform(np.linalg.inv(placement))
                zs = (1, g.PIN_Z, g.LENGTH / 2, g.LENGTH - g.PIN_Z, g.LENGTH - 1)
            readings = []
            for z in zs:
                for depth in (0.8, 2.5):
                    c = np.array([g.POST / 2 - depth, g.PANEL, z])
                    readings.extend(
                        [
                            slot_width(mesh, c, np.array([0, 1, 0])),
                            slot_width(mesh, c[[1, 0, 2]], np.array([1, 0, 0])),
                        ]
                    )
            values[name] = readings
        assert all(
            abs(v - width) < 0.002 for readings in values.values() for v in readings
        ), values
        result[family] = {
            "stock_mm": stock,
            "slot_mm": width,
            "mesh_width_range_mm": {
                k: [min(readings), max(readings)] for k, readings in values.items()
            },
        }
    return result


def check_head_marks():
    # Section the delivered STL inside the exposed face: an outer boundary
    # plus one closed loop per engraving. Fit parts stay in assembly coordinates.
    result = {}
    for name, (count, dots) in {
        "pin-perfect": (1, False),
        "pin-snug": (2, False),
        "pin-loose": (3, False),
        **{n: (i, True) for i, n in enumerate(g.TRIAL_PINS, 1)},
    }.items():
        mesh = trimesh.load_mesh(OUT / "parts" / (name + ".stl"))

        def section(x):
            from scipy.sparse import coo_matrix
            from scipy.sparse.csgraph import connected_components

            segments = trimesh.intersections.mesh_plane(mesh, [1, 0, 0], [x, 0, 0])
            points, indices = np.unique(
                np.round(segments.reshape(-1, 3), 6), axis=0, return_inverse=True
            )
            edges = indices.reshape(-1, 2)
            assert np.all(np.bincount(indices.flatten()) == 2), "Open contour"
            graph = coo_matrix(
                (np.ones(len(edges)), edges.T), shape=(len(points), len(points))
            )
            n, component = connected_components(graph, directed=False)
            return [points[component == i] for i in range(n)]

        loops = [path for path in section(-17.35) if np.ptp(path[:, 1]) < 2]
        assert len(loops) == count and len(section(-17.07)) == 1, name
        for i, path in enumerate(sorted(loops, key=lambda p: p[:, 1].min())):
            lo, hi = path.min(axis=0), path.max(axis=0)
            assert abs((lo[1] + hi[1]) / 2 - (i - (count - 1) / 2) * 1.5) < 0.02
            assert abs((lo[2] + hi[2]) / 2 - g.SLAB / 2) < 0.02
            dims = hi - lo
            assert abs(dims[2] - dims[1] - (0 if dots else 1.12)) < 0.04
        result[name] = {
            "face": "outward (-X)",
            "mark": "dot" if dots else "line",
            "count": count,
        }
    return result


def check_detent_pins():
    # The pocket and both key bores are identical in Snug and Loose keys.
    key = g.key(0.10).translate((0, 0, -g.HALF))
    fixtures = {
        "plate": (g.plate(), g.PIN_Z),
        "leg": (g.leg(2.75), g.PIN_Z),
        "foot": (g.foot().translate((0, 0, -g.GROUP)), -g.PIN_Z),
    }
    result = {}
    cases = [
        (name, gap, g.trial_pin(gap), mark, 0.40, 1.45)
        for mark, (name, gap) in enumerate(g.TRIAL_PINS.items(), 1)
    ]
    cases.append(("pin-perfect", -0.12, g.perfect_pin(), 1, 0.42, 1.50))
    for name, gap, pin, mark, peak_increment, angle in cases:
        mesh = trimesh.load_mesh(OUT / "parts" / (name + ".stl"))

        # Recover the two outermost Y intersections from the actual mesh at mid-height.
        def width_at(x):
            section = mesh.section(plane_normal=[1, 0, 0], plane_origin=[x, 0, 0])
            return float(np.ptp(section.vertices[:, 1]))

        width = width_at(-1.6)
        peak = width_at(0)
        assert abs(width - (4.8 - 2 * gap)) < 0.001
        assert abs(peak - width - peak_increment) < 0.001
        slit = slot_width(mesh, np.array([-2, 0, 1.8]), np.array([0, 1, 0]))
        assert abs(slit - 0.85) < 0.001
        for housing, z in fixtures.values():
            pins(housing, key, pin, z, angle=angle)
        # In the bare key the seated detent blocks rigid translation either way.
        for d in (-3, 3):
            assert (
                overlap(key, g.frame(pin.translate((d, 0, -g.SLAB / 2)), g.PIN_Z))
                > 0.01
            )
        result[name] = dict(
            land_width_mm=round(width, 3),
            peak_width_mm=round(peak, 3),
            pocket_relief_per_face_mm=round((5.56 - peak) / 2, 3),
            slit_mm=slit,
            head_marks=mark,
            relaxed_seating=True,
            compressed_path_angle_deg=angle,
        )
        if name == "pin-perfect":
            # Sweep clearance: all portions of the spring that enter the 4.80
            # throat must fit the full width, even between sampled axial poses.
            moving = compress(pin, angle)
            spring = moving.intersect(box(31, 10, 5, (5.5, 0, 0)))
            bounds = spring.val().BoundingBox()
            throat_margin = 2.40 - max(bounds.ymax, -bounds.ymin)
            assert throat_margin > 0, throat_margin
            tips = moving.intersect(box(0.25, 10, 5, (17.0, 0, 0))).solids().vals()
            assert len(tips) == 2
            tip_gap = tips[0].distance(tips[1])
            assert tip_gap > 0.001, tip_gap
            result[name].update(
                compressed_throat_margin_mm=round(throat_margin, 4),
                compressed_tip_gap_mm=round(tip_gap, 4),
            )
    return result


def main():
    report = {
        "print_packages": packages(),
        "exported_slots": check_exported_slots(),
        "detent_pins": check_detent_pins(),
        "pin_identification": check_head_marks(),
        "families": {},
    }
    plate = g.plate()
    assert abs(plate.val().BoundingBox().zmax - g.PLATE_HEIGHT) < 0.001
    stacked = plate.translate((0, 0, g.PLATE_HEIGHT))
    assert overlap(plate, stacked) < 1e-6
    contact = plate.intersect(stacked.translate((0, 0, -0.01)))
    pads = contact.solids().vals()
    assert len(pads) >= 5 and vol(contact) / 0.01 > 200
    from scipy.spatial import ConvexHull

    hull = ConvexHull([(v.X, v.Y) for pad in pads for v in pad.Vertices()])
    center = plate.val().Center()
    stack_margin = min(-(a * center.x + b * center.y + c) for a, b, c in hull.equations)
    assert stack_margin > 3
    report["stack"] = {
        "height_mm": g.PLATE_HEIGHT,
        "two_plates_mm": 2 * g.PLATE_HEIGHT,
        "contact_patches": len(pads),
        "contact_area_mm2": round(vol(contact) / 0.01, 2),
        "centroid_margin_mm": round(stack_margin, 2),
    }
    for family, (nom, width) in g.PANELS.items():
        post = g.leg(width)
        top = g.SEAT - g.SLAB
        rotated = post.rotate((0, 0, g.LENGTH / 2), (1, 1, g.LENGTH / 2), 180)
        assert vol(rotated.cut(post)) < 1e-5
        # Full-length net ligament witnesses immediately behind each panel slot,
        # including both pin stations and the slicer-filled midspan.
        witness = box(5.0, width + 0.5, g.LENGTH - 1.2, (11.05, g.PANEL, g.LENGTH / 2))
        for w in (witness, witness.mirror((1, -1, 0))):
            assert vol(w.cut(post)) < 1e-5, ("slot backing", family)
        blank = g.prism(g.octagon(g.POST), g.LENGTH)
        assert vol(post.cut(blank)) < 1e-6
        groove = g.gap_cut(width, g.LENGTH, 0).intersect(blank)
        socket_gap = groove.val().distance(g.socket(0, True, True).val())
        mouth_gap = groove.val().distance(g.guide(g.PIN_Z, True).val())
        assert min(socket_gap, mouth_gap) > 5.0, (family, socket_gap, mouth_gap)
        assert vol(g.foot(width).cut(g.foot())) < 1e-6
        for style, foot, floor in (
            ("vent", g.foot(), g.GROUP),
            ("low", g.foot(width), g.SLAB),
        ):
            for label, gap in g.FITS.items():
                key, pin = g.key(gap), g.pin(gap)
                parts = assembly(post, foot, plate, key, pin)
                for (a, p), (b, q) in combinations(parts.items(), 2):
                    assert overlap(p, q) < 1e-5, (
                        family,
                        style,
                        label,
                        a,
                        b,
                        overlap(p, q),
                    )
                for holder in ("foot", "plate"):
                    shoulder = parts[holder]
                    other = parts["post"].translate(
                        (0, 0, -0.02 if holder == "foot" else 0.02)
                    )
                    assert overlap(shoulder, other) / 0.02 > 300
                reversed_key = key.rotate((0, 0, g.HALF), (1, 1, g.HALF), 180)
                for name, dc in (("upper_key", top), ("lower_key", g.GROUP)):
                    reversed_pose = reversed_key.translate((0, 0, dc - g.HALF))
                    for part_name, part in parts.items():
                        if part_name != name:
                            assert overlap(reversed_pose, part) < 1e-5
                # Key face-normal clearance for all eight facets, away from bore and lead-ins.
                strip = parts["upper_key"].intersect(box(40, 40, 0.25, (0, 0, top + 2)))
                for angle in np.arange(8) * np.pi / 4:
                    for d, hit in ((gap - 0.01, False), (gap + 0.01, True)):
                        assert (
                            overlap(
                                strip.translate(
                                    (d * np.cos(angle), d * np.sin(angle), 0)
                                ),
                                parts["plate"],
                            )
                            > 1e-5
                        ) == hit
                # The thin stock must compress by 0.05 mm to enter. Check the
                # seated envelope independently of the cardboard's springback.
                panel = box(
                    65,
                    min(nom, width),
                    top - floor,
                    (
                        g.POST / 2 - g.GROOVE_DEPTH + 0.55 + 32.5,
                        g.PANEL,
                        (top + floor) / 2,
                    ),
                )
                for panel_piece in (panel, panel.mirror((1, -1, 0))):
                    for p in parts.values():
                        assert overlap(panel_piece, p) < 1e-5, (
                            "panel",
                            family,
                            style,
                            label,
                        )
                    assert (
                        overlap(panel_piece.translate((0, 0, 0.15)), parts["plate"])
                        > 0.15
                    )
                    assert overlap(panel_piece.translate((0, 0, -0.15)), foot) > 0.15
                # For tabletop placement the protruding bottom of the key is the support polygon.
                cluster = [parts[n] for n in ("upper_key", "plate_pin", "plate")]
                mass = sum(vol(p) for p in cluster)
                cx, cy = [
                    sum(vol(p) * getattr(p.val().Center(), axis) for p in cluster)
                    / mass
                    for axis in ("x", "y")
                ]
                inradius = (g.KEY - 2 * gap) / 2 - 0.9 - 1.1
                margin = min(
                    inradius - cx * np.cos(a) - cy * np.sin(a)
                    for a in np.arange(8) * np.pi / 4
                )
                assert margin > 0, ("tabletop", cx, cy, margin)
                step = cq.importers.importStep(
                    str(OUT / "cad" / f"{family}-{style}-{label}.step")
                )
                assert (
                    len(step.solids().vals()) == 9
                    and step.val().isValid()
                    and isclose(vol(step), sum(map(vol, parts.values())), rel_tol=1e-6)
                )
                report["families"][f"{family}-{style}-{label}"] = dict(
                    gap_mm=floor,
                    panel_top_mm=top,
                    tested_groove_backing_mm=5.0,
                    groove_to_socket_mm=round(socket_gap, 3),
                    groove_to_pin_mm=round(mouth_gap, 3),
                    tabletop_margin_mm=round(margin, 2),
                    assembly_pairs=36,
                )
                if family == "board-2p75" and style == "low":
                    for holder, insert, z in (
                        ("foot", "lower_key", g.GROUP - g.PIN_Z),
                        ("post", "lower_key", g.GROUP + g.PIN_Z),
                        ("post", "upper_key", top - g.PIN_Z),
                        ("plate", "upper_key", top + g.PIN_Z),
                    ):
                        pins(parts[holder], parts[insert], pin, z)
                        if label == "snug":
                            pins(parts[holder], parts[insert], g.pin(0.1, 0.95), z)
                        if holder == "plate":
                            # Finger-pad approach above the deck to the head.
                            pad = box(14, 10, 7, (-g.POST / 2 - 7, 0, 2))
                            assert overlap(parts[holder], g.frame(pad, z)) < 1e-5
                        for axis in ((0, 0, 1), (1 / sqrt(2), -1 / sqrt(2), 0)):
                            limits = []
                            for sign in (-1, 1):
                                low, high = 0.0, 1.0
                                for _ in range(7):
                                    mid = (low + high) / 2
                                    moved = g.frame(
                                        pin.translate((0, 0, -g.SLAB / 2)), z
                                    ).translate(tuple(sign * mid * v for v in axis))
                                    if (
                                        overlap(moved, parts[holder])
                                        + overlap(moved, parts[insert])
                                        > 1e-6
                                    ):
                                        high = mid
                                    else:
                                        low = mid
                                limits.append(round(high, 3))
                            assert min(limits) >= 0.095 and sum(limits) < 0.85, (
                                holder,
                                label,
                                axis,
                                limits,
                            )
                            report["families"][f"{family}-{style}-{label}"].setdefault(
                                "pin_free_travel_mm", {}
                            ).setdefault(holder + str(z), {})[
                                "vertical" if axis[2] else "side"
                            ] = limits
                print(family, style, label, flush=True)
    (OUT / "validation" / "fit-checks.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
