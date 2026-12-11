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


def compress(pin, angle=1.10, root=-13.6):
    # Piecewise rigid witness for the motion envelope, not a force calculation.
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


def pins(housing, insert, pin, z, angle=1.10, root=-13.6):
    p = pin.translate((0, 0, -g.SLAB / 2))

    def pose(shape, d):
        return g.frame(shape.translate((d, 0, 0)), z)

    assert overlap(housing, pose(p, 0)) + overlap(insert, pose(p, 0)) < 1e-5
    assert overlap(insert, pose(p, -4)) > 0.01
    assert overlap(housing, pose(p, 0.4)) > 0.02
    assert overlap(insert.translate((0, 0, 1.2)), pose(p, 0)) > 0.2
    assert overlap(housing.translate((0, 0, 1.2)), pose(p, 0)) > 0.2
    moving = compress(pin, angle, root)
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
        if f.stem.startswith("leg-"):
            assert np.allclose(m.extents, (232, 34.8, 34.8), atol=0.001), f
        p = cq.importers.importStep(str(WORK / "v2-steps" / (f.stem + ".step")))
        b = p.val().BoundingBox()
        assert np.allclose(m.extents, [b.xlen, b.ylen, b.zlen], atol=0.04)
        assert isclose(m.volume, vol(p), rel_tol=0.0003)
        count += 1
    assert count == 17 + len(g.WIDTH_TRIALS) + len(g.DETENT_TRIALS)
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
        for name in ("leg-" + family, "foot-low-" + family):
            mesh = trimesh.load_mesh(parts / (name + ".stl"))
            zs = (g.SLAB + 1, g.GROUP - 1)
            if name.startswith("leg-"):
                mesh.apply_transform(np.linalg.inv(bed))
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
        **{n: (i, False) for i, n in enumerate(g.WIDTH_TRIALS, 1)},
        **{n: (params[2], True) for n, params in g.DETENT_TRIALS.items()},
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
        depth = 0.32 if name in g.TRIAL_PINS else 0.42
        production = name in {"pin-perfect", "pin-snug", "pin-loose"}
        if production:
            depth = 0.54
        floor = -17.40 + depth
        assert len(loops) == count and len(section(floor + 0.005)) == 1, name
        floor_loops = [
            path for path in section(floor - 0.005) if np.ptp(path[:, 1]) < 2
        ]
        assert len(floor_loops) == count, name
        if production:
            assert all(
                abs(np.ptp(path[:, 1]) - 0.44) < 0.015 for path in floor_loops
            ), name
        expected = [(1.5 * (i - (count - 1) / 2), g.SLAB / 2) for i in range(count)]
        if count == 4 and dots:
            expected = [(y, z) for y in (-0.8, 0.8) for z in (1.10, 2.50)]
        for path in loops:
            lo, hi = path.min(axis=0), path.max(axis=0)
            center = ((lo + hi) / 2)[1:]
            match = next(p for p in expected if np.linalg.norm(center - p) < 0.025)
            expected.remove(match)
            dims = hi - lo
            if production:
                assert abs(dims[2] - 1.96) < 0.03 and abs(dims[1] - 0.893) < 0.03
            else:
                assert abs(dims[2] - dims[1] - (0 if dots else 1.12)) < 0.04
        result[name] = {
            "face": "outward (-X)",
            "mark": "dot" if dots else "line",
            "count": count,
            "depth_mm": depth,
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
    return result


def check_width_trials():
    key = g.key(0.10).translate((0, 0, -g.HALF))
    plate = g.plate()
    result = {}
    for name, gap in g.WIDTH_TRIALS.items():
        pin = g.width_trial_pin(gap)
        mesh = trimesh.load_mesh(OUT / "parts" / (name + ".stl"))

        def width(x):
            cut = mesh.section(plane_normal=[1, 0, 0], plane_origin=[x, 0, 0])
            return round(float(np.ptp(cut.vertices[:, 1])), 3)

        shank, land, peak = width(-10), width(-1.6), width(0.8)
        assert shank == width(8) == round(4.80 - gap, 3)
        assert peak == round(5.56 - gap, 3)
        assert abs(peak - land - 0.44) < 1e-5
        assert abs(mesh.extents[2] - 3.60) < 1e-5
        # Conservative piecewise-rigid travel check, not a prediction of force.
        angle = 1.45
        pins(plate, key, pin, g.PIN_Z, angle=angle, root=-14.8)
        seated = pin.translate((0, 0, -g.SLAB / 2))
        for dx in (-3, 3):
            assert overlap(key, g.frame(seated.translate((dx, 0, 0)), g.PIN_Z)) > 0.01
        result[name] = dict(
            total_clearance_mm=gap,
            shank_mm=shank,
            shoulder_mm=land,
            peak_mm=peak,
            height_mm=3.60,
            compressed_path_angle_deg=angle,
        )
    return result


def check_interference_trials():
    # The seated and moving prongs intentionally deflect. Cross-sections screen
    # available closing travel; they do not predict insertion force or springback.
    result = {}
    for name, (gap, scale, dots) in g.DETENT_TRIALS.items():
        mesh = trimesh.load_mesh(OUT / "parts" / (name + ".stl"))

        def span(x):
            cut = mesh.section(plane_normal=[1, 0, 0], plane_origin=[x, 0, 0])
            return float(np.ptp(cut.vertices[:, 1]))

        shank, shoulder, peak = (span(x) for x in (-10, -1.6, 0.8))
        assert abs(shank - (4.80 - gap)) < 0.001
        assert abs(shoulder - (5.12 - gap)) < 0.001
        assert abs((peak - shoulder) - 0.44 * scale) < 0.001
        assert mesh.is_volume and abs(mesh.extents[2] - 3.60) < 0.001
        residual = []
        for x in (-10, -3.15, -2.05, -0.30, 0.40, 0.80, 1.15, 2.05, 2.20, 3.15, 10):
            slit = slot_width(mesh, np.array([x, 0, 1.8]), np.array([0, 1, 0]))
            residual.append(slit - max(0, span(x) - 4.80))
        assert min(residual) > 0.04, (name, residual)
        result[name] = dict(
            dots=dots,
            shank_mm=round(shank, 3),
            shoulder_mm=round(shoulder, 3),
            peak_mm=round(peak, 3),
            peak_over_pocket_mm=round(peak - 5.56, 3),
            min_local_slit_after_throat_closure_mm=round(min(residual), 3),
        )
    return result


def production_checks(plate):
    # Independently measure both exported rim arms at working height near both ends.
    mesh = trimesh.load_mesh(OUT / "parts/plate.stl")
    channels = []
    for x in (27, 40, 53):
        for z in (5, 11, 16):
            for flip in (False, True):
                pos = np.array([x, -g.CENTER + 8, z])
                axis = np.array([0, 1, 0])
                if flip:
                    pos, axis = pos[[1, 0, 2]], axis[[1, 0, 2]]
                channels.append(slot_width(mesh, pos, axis))
    assert np.allclose(channels, 16.00, atol=0.001), channels
    from math import dist

    stop_faces = mesh.triangles[
        (mesh.face_normals[:, 2] < -0.99)
        & np.all(abs(mesh.triangles[:, :, 2] - g.HALF) < 0.001, axis=1)
    ]
    assert len(stop_faces) == 8
    span = max(dist(a, b) for face in stop_faces for a, b in combinations(face, 2))
    assert span < 3.70
    stop_areas = {}
    for label, gap in g.FITS.items():
        k = g.key(gap).translate((0, 0, -g.HALF))
        assert overlap(plate, k) < 1e-5
        reverse = (
            g.key(gap)
            .rotate((0, 0, g.HALF), (1, 1, g.HALF), 180)
            .translate((0, 0, -g.HALF))
        )
        assert overlap(plate, reverse) < 1e-5
        assert (
            len(plate.intersect(reverse.translate((0, 0, 0.01))).solids().vals()) == 8
        )
        pads = plate.intersect(k.translate((0, 0, 0.01))).solids().vals()
        assert len(pads) == 8 and min(v.Volume() / 0.01 for v in pads) > 0.15
        stop_areas[label] = round(sum(v.Volume() for v in pads) / 0.01, 3)
    prod = {}
    for name, shaft, peak in (
        ("perfect", 4.90, 5.76),
        ("snug", 4.70, 5.76),
        ("loose", 4.60, 5.56),
    ):
        pin = trimesh.load_mesh(OUT / "parts" / ("pin-" + name + ".stl"))
        assert abs(pin.extents[2] - 3.60) < 0.001
        residual = []
        for x in (-10, -3.15, -2.0, -0.3, 0.4, 0.8, 1.15, 2.1, 3.15, 10):
            expected = np.interp(
                x, [-3.15, 0.4, 1.15, 3.15], [shaft, peak, peak, shaft]
            )
            cut = pin.section(plane_normal=[1, 0, 0], plane_origin=[x, 0, 0])
            w = np.ptp(cut.vertices[:, 1])
            assert abs(w - expected) < 0.001, (name, x, w, expected)
            residual.append(
                slot_width(pin, np.array([x, 0, 1.8]), np.array([0, 1, 0]))
                - max(0, w - 4.80)
            )
        assert min(residual) > 0.04
        # Rigid prong rotations give a seated envelope witness, not a force model.
        k = g.key(0.2 if name == "loose" else 0.1).translate((0, 0, -g.HALF))
        raw = g.production_pin(name)
        centered = raw.translate((0, 0, -g.SLAB / 2))
        tool = g.pusher().translate((17.14, 0, -1.5))
        contact = min(
            overlap(centered.intersect(box(40, 8, 6, (0, side * 4, 0))), tool) / 0.01
            for side in (-1, 1)
        )
        assert contact > 2
        relaxed = g.frame(centered, g.PIN_Z)
        seated = g.frame(compress(raw, 0.60, -14.8), g.PIN_Z)
        # Even a line-to-line seated peak has to pass the narrower throat to exit.
        for shift in (-4, 4):
            assert (
                overlap(k, g.frame(centered.translate((shift, 0, 0)), g.PIN_Z)) > 0.01
            )
        relaxed_overlap = overlap(k, relaxed)
        if peak == 5.56:
            assert relaxed_overlap < 1e-5, (name, relaxed_overlap)
        else:
            assert relaxed_overlap > 1e-5, (name, relaxed_overlap)
        assert overlap(k, seated) + overlap(plate, seated) < 1e-5
        prod[name] = dict(
            shaft_mm=shaft,
            peak_mm=peak,
            pocket_interference_mm=round(peak - 5.56, 2),
            local_slit_margin_mm=round(min(residual), 3),
            pusher_contact_per_tip_mm2=round(contact, 3),
        )
    return dict(
        rim_width_mm=round(min(channels), 3),
        key_stop_depth_mm=g.HALF,
        key_stop_contact_mm2=stop_areas,
        stop_bridge_span_mm=round(span, 3),
        pins=prod,
    )


def main():
    report = {
        "print_packages": packages(),
        "exported_slots": check_exported_slots(),
        "detent_pins": check_detent_pins(),
        "width_trials": check_width_trials(),
        "interference_trials": check_interference_trials(),
        "pin_identification": check_head_marks(),
        "families": {},
    }
    plate = g.plate()
    assert abs(plate.val().BoundingBox().zmax - g.PLATE_HEIGHT) < 0.001
    report["production"] = production_checks(plate)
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
                key, pin = g.key(gap), g.production_pin(label)
                parts = assembly(post, foot, plate, key, pin)
                # Measure the deck surface inside a rim channel from the foot sole.
                deck = (
                    parts["plate"]
                    .val()
                    .intersect(
                        box(1, 1, 500, (40, -g.CENTER + g.RIM_WIDTH / 2, 150)).val()
                    )
                )
                seat = deck.BoundingBox().zmax - foot.val().BoundingBox().zmin
                assert abs(seat - 260.8) < 0.001, (family, style, seat)
                # STEP files show the as-printed (relaxed) pins. Check assembled
                # pairs with a mildly deflected pin sized to clear both key bores.
                seated = compress(pin, 0.60, -14.8).translate((0, 0, g.SLAB / 2))
                fitted = assembly(post, foot, plate, key, seated)
                for (a, p), (b, q) in combinations(fitted.items(), 2):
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
                    for part_name, part in fitted.items():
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
                    rim_seat_mm=round(seat, 3),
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
                        # The service tool and guides are shared with the free-fit
                        # reference. Production preload and fork travel are checked
                        # separately by production_checks and the seated assembly.
                        pins(parts[holder], parts[insert], g.pin(gap), z)
                        if label == "snug":
                            pins(parts[holder], parts[insert], g.pin(0.1, 0.95), z)
                        if holder == "plate":
                            # Finger-pad approach above the deck to the head.
                            pad = box(14, 10, 7, (-g.POST / 2 - 7, 0, 2))
                            assert overlap(parts[holder], g.frame(pad, z)) < 1e-5
                print(family, style, label, flush=True)
    (OUT / "validation" / "fit-checks.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
