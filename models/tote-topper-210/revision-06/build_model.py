"""Tote Topper 210: fit-first fully printed supports. Millimeters, Z up."""

from pathlib import Path
import json
import math
import zipfile
import xml.etree.ElementTree as ET
import cadquery as cq
import trimesh
from PIL import Image, ImageDraw, ImageFont
from render_preview import render_scene

OUT = Path(__file__).resolve().parent
HEIGHT = 210.0
RIM_WIDTH = 15.0
CLEARANCE = 0.4
CHANNEL = RIM_WIDTH + CLEARANCE
CENTER = 27.0
SOCKET_WIDTH = 24.5
POST_KEY_WIDTH = 24.30
POST_TEST_HEIGHT = 10.0
FLOOR = 5.0


def box(x, y, z, at):
    return cq.Workplane("XY").box(x, y, z, centered=(True, True, False)).translate(at)


CORNER_OFFSET = 2 - math.sqrt(2)
SOCKET_CORNER = 2.0 + CORNER_OFFSET * 0.25  # Preserved revision 05 socket.
SIDE_GAP = (SOCKET_WIDTH - POST_KEY_WIDTH) / 2
POST_KEY_CORNER = SOCKET_CORNER - CORNER_OFFSET * SIDE_GAP
EDGE_BREAK = 0.5


def flat_prism(width, height, corner, at):
    return box(width, width, height, at).edges("|Z").chamfer(corner)


def key(z):
    return (
        flat_prism(POST_KEY_WIDTH, FLOOR, POST_KEY_CORNER, (CENTER, CENTER, z))
        .edges(">Z")
        .chamfer(0.5)
    )


def selected_chamfer(part, predicate, amount):
    edges = [e for e in part.edges().vals() if predicate(e)]
    assert edges, "Expected chamfer edges missing"
    return part.newObject(edges).chamfer(amount)


def guides(length, y_end):
    # Straight end walls; explicit cross-section removes the old corner facet.
    # The larger 2 mm inner lead-in leaves 10 mm of straight locating height.
    left = [
        SLOPE_BASE,
        (0, 4.8),
        (0, 15),
        (-2, 17),
        (-5.5, 17),
        (-6, 16.5),
        (-6, 14.6),
        SLOPE_TOP,
    ]
    result = None
    for points in [left, [(CHANNEL - x, z) for x, z in left]]:
        g = (
            cq.Workplane("XZ")
            .polyline(points)
            .close()
            .extrude(length)
            .translate((0, y_end, 0))
        )
        # Bevel exposed edges of the long sloping buttress at each end.
        g = selected_chamfer(
            g,
            lambda e: e.BoundingBox().zlen > 5
            and e.BoundingBox().xlen > 2
            and e.BoundingBox().ylen < 1e-6,
            0.5,
        )
        # Small breaks on the top end edges; leave the upright end wall straight.
        g = selected_chamfer(
            g,
            lambda e: abs(e.Center().z - 17) < 1e-6 and e.BoundingBox().ylen < 1e-6,
            0.4,
        )
        result = g if result is None else result.union(g)
    for y, direction in [(y_end - length, 1), (y_end, -1)]:
        for edge, sign in [(0, -1), (CHANNEL, 1)]:
            wedge = (
                cq.Workplane("XY")
                .workplane(offset=FLOOR)
                .polyline([(edge, y), (edge + sign, y), (edge, y + direction * 2)])
                .close()
                .extrude(13)
            )
            result = result.cut(wedge)
    return result


# The toe is the actual sloped-face intersection with the rim seating plane.
# Use the same two profile points as guides(), not a guessed inset.
SLOPE_BASE = (-11.0, 4.8)
SLOPE_TOP = (-6.286, 13.474)
TOE_X = SLOPE_BASE[0] + (FLOOR - SLOPE_BASE[1]) * (SLOPE_TOP[0] - SLOPE_BASE[0]) / (
    SLOPE_TOP[1] - SLOPE_BASE[1]
)
GUIDE_END = 90.0
PLATE_MIN = TOE_X - EDGE_BREAK
PLATE_MAX = GUIDE_END + EDGE_BREAK
# Parallel inward offset of the 45-degree edge meets the opposite buttress toe.
DIAGONAL_SUM = GUIDE_END + CHANNEL - TOE_X + math.sqrt(2) * EDGE_BREAK


def plate_blank():
    low, high = PLATE_MIN, PLATE_MAX
    diagonal = DIAGONAL_SUM - high
    # The large 45-degree edge is already a corner cut; no extra tiny facet
    # is inserted at its ends. Only the other three square corners get cuts.
    outline = [
        (low + 2, low),
        (high - 2, low),
        (high, low + 2),
        (high, diagonal),
        (diagonal, high),
        (low + 2, high),
        (low, high - 2),
        (low, low + 2),
    ]
    return (
        cq.Workplane("XY")
        .polyline(outline)
        .close()
        .extrude(FLOOR)
        .edges("#Z")
        .chamfer(EDGE_BREAK)
    )


def compact_coupon():
    floor = box(CHANNEL + 24, 20, FLOOR, (CHANNEL / 2, 0, 0)).edges("|Z").chamfer(2)
    floor = floor.edges("#Z").chamfer(EDGE_BREAK)
    return floor.union(guides(18, 9))


def saddle():
    p = plate_blank()
    top_wire = p.faces(">Z").val().outerWire()
    # Shared boundary: guide roots end exactly where the plate chamfer starts.
    # Extend the mask below the seat to preserve a positive union overlap.
    footprint = (
        cq.Workplane("XY").add(top_wire.translate((0, 0, -1))).toPending().extrude(31)
    )
    guide = guides(30, GUIDE_END).intersect(footprint)
    p = p.union(guide).union(guide.rotate((0, 0, 0), (0, 0, 1), 90).mirror("YZ"))
    hole = flat_prism(SOCKET_WIDTH, 7, SOCKET_CORNER, (CENTER, CENTER, -1))
    p = p.cut(hole)

    # True parallel offset of the key's straight AND diagonal faces.
    def wire(width, corner, z):
        return (
            flat_prism(width, 1, corner, (CENTER, CENTER, z - 1))
            .faces(">Z")
            .val()
            .outerWire()
        )

    expanded = SOCKET_CORNER + CORNER_OFFSET * 0.5
    bottom = cq.Solid.makeLoft(
        [wire(SOCKET_WIDTH + 1, expanded, 0), wire(SOCKET_WIDTH, SOCKET_CORNER, 0.5)],
        ruled=True,
    )
    top = cq.Solid.makeLoft(
        [wire(SOCKET_WIDTH, SOCKET_CORNER, 4.5), wire(SOCKET_WIDTH + 1, expanded, 5)],
        ruled=True,
    )
    return p.cut(bottom).cut(top)


def leg():
    foot = flat_prism(110, 7, 12, (CENTER, CENTER, 0)).edges("#Z").chamfer(1)
    post = (
        flat_prism(32, HEIGHT - FLOOR - 7, 2, (CENTER, CENTER, 7))
        .edges(">Z")
        .chamfer(0.5)
    )
    lower = flat_prism(64, 1, 4, (CENTER, CENTER, 6)).faces(">Z").val().outerWire()
    upper = flat_prism(32, 1, 2, (CENTER, CENTER, 24)).faces(">Z").val().outerWire()
    gusset = cq.Solid.makeLoft([lower, upper], ruled=True)
    return foot.union(post).union(gusset).union(key(HEIGHT - FLOOR))


def post_test(full_leg):
    cut_height = HEIGHT - POST_TEST_HEIGHT
    upper_section = box(40, 40, POST_TEST_HEIGHT, (CENTER, CENTER, cut_height))
    return full_leg.intersect(upper_section).translate((0, 0, -cut_height))


def export(name, p, limit):
    assert len(p.solids().vals()) == 1 and p.val().isValid(), name
    path = OUT / (name + ".stl")
    cq.exporters.export(p, str(path), tolerance=0.04, angularTolerance=0.1)
    m = trimesh.load_mesh(path)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0, name
    assert all(m.extents[i] <= limit[i] for i in range(3)), (name, m.extents)
    assert abs(m.bounds[0, 2]) < 0.001, (name, m.bounds)
    # Neutral geometry-only 3MF, not a printer preset or sliced job.
    positioned = m.copy()
    positioned.apply_translation([-m.bounds[0, 0] + 10, -m.bounds[0, 1] + 10, 0])
    ns = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
    root = ET.Element("model", xmlns=ns, unit="millimeter")
    resources = ET.SubElement(root, "resources")
    obj = ET.SubElement(resources, "object", id="1", type="model", name=name)
    mesh = ET.SubElement(obj, "mesh")
    vertices = ET.SubElement(mesh, "vertices")
    triangles = ET.SubElement(mesh, "triangles")
    for v in positioned.vertices:
        ET.SubElement(
            vertices, "vertex", **{k: str(float(a)) for k, a in zip(["x", "y", "z"], v)}
        )
    for f in positioned.faces:
        ET.SubElement(
            triangles,
            "triangle",
            **{k: str(int(a)) for k, a in zip(["v1", "v2", "v3"], f)},
        )
    ET.SubElement(ET.SubElement(root, "build"), "item", objectid="1")
    with zipfile.ZipFile(OUT / (name + ".3mf"), "w", zipfile.ZIP_DEFLATED) as z:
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
    return {
        "bounds_mm": m.bounds.tolist(),
        "size_mm": m.extents.tolist(),
        "solid_volume_mm3": m.volume,
        "watertight": True,
        "cad_valid": True,
    }


def main():
    s = saddle()
    l = leg()
    stub = post_test(l)
    parts = {
        "00-compact-rim-test": compact_coupon(),
        "01-corner-fit-saddle": s,
        "02-post-key-fit-test": stub,
        "03-leg-U1-print-four": l,
    }
    results = {
        n: export(n, p, (270, 270, 270) if n.startswith("03") else (180, 180, 180))
        for n, p in parts.items()
    }
    assembled = s.translate((0, 0, HEIGHT - FLOOR))
    overlap = (
        l.intersect(assembled).val().Volume()
        if l.intersect(assembled).solids().size()
        else 0
    )
    assert overlap < 0.001, overlap
    assy = cq.Assembly(name="Tote Topper 210 prototype")
    assy.add(l, name="leg")
    assy.add(assembled, name="saddle")
    assy.export(str(OUT / "tote-topper-210-assembly.step"))
    results["assembly"] = {
        "rim_rest_height_mm": HEIGHT,
        "saddle_post_overlap_mm3": overlap,
        "key_width_mm": POST_KEY_WIDTH,
        "socket_width_mm": SOCKET_WIDTH,
        "key_normal_clearance_mm": SIDE_GAP,
        "rim_channel_width_mm": CHANNEL,
        "rim_wall_height_mm": 12,
        "rim_wall_thickness_mm": 6,
        "external_buttress_height_above_seat_mm": 9,
        "revision_05_plate_rim_fit": "User reports snug retention even upside down and no visible rim flex",
        "revision_06_key_physical_fit_tested": False,
        "load_and_tip_testing_complete": False,
        "panels_and_cross_bracing_included": False,
        "leg_keyholes_included": False,
        "plate_corner_chamfer_mm": 2.0,
        "socket_corner_chamfer_mm": SOCKET_CORNER,
        "inner_lead_in_mm": 2.0,
        "plate_edge_min_mm": PLATE_MIN,
        "plate_edge_max_mm": PLATE_MAX,
        "sloped_toe_at_seat_x_mm": TOE_X,
        "diagonal_outer_sum_mm": DIAGONAL_SUM,
    }
    (OUT / "validation.json").write_text(json.dumps(results, indent=2) + "\n")
    render_scene(
        [(l, (0.25, 0.36, 0.31)), (assembled, (0.94, 0.4, 0.14))],
        OUT / "_leg.png",
        focus=(27, 27, 108),
        scale=3.3,
    )
    render_scene([(s, (0.94, 0.4, 0.14))], OUT / "_fit.png", focus=(43, 43, 6), scale=7)
    render_scene(
        [(compact_coupon(), (0.94, 0.4, 0.14))],
        OUT / "compact-test-preview.png",
        focus=(CHANNEL / 2, 0, 7),
        scale=18,
    )
    render_scene(
        [(s.rotate((39, 39, 0), (40, 39, 0), 180), (0.94, 0.4, 0.14))],
        OUT / "underside-preview.png",
        focus=(39, 39, -5),
        scale=7,
    )
    render_scene(
        [(s.rotate((39, 39, 0), (39, 39, 1), 180), (0.94, 0.4, 0.14))],
        OUT / "reverse-preview.png",
        focus=(39, 39, 6),
        scale=7,
    )
    render_scene(
        [(stub, (0.25, 0.36, 0.31))],
        OUT / "post-key-test-preview.png",
        focus=(27, 27, 5),
        scale=18,
    )
    canvas = Image.new("RGB", (2000, 1060), (247, 245, 250))
    d = ImageDraw.Draw(canvas)
    font = "/System/Library/Fonts/Helvetica.ttc"
    h = ImageFont.truetype(font, 34)
    b = ImageFont.truetype(font, 23)
    d.text((55, 25), "TOTE TOPPER 210 / REVISION 06", font=h, fill="#243b32")
    for i, n in enumerate(["_leg.png", "_fit.png"]):
        canvas.paste(Image.open(OUT / n), (i * 1000, 95))
        (OUT / n).unlink()
    d.text((60, 82), "210 mm rim rest / 110 mm broad foot", font=b, fill="#243b32")
    d.text(
        (1040, 82),
        "Test the 24.30 mm key before printing legs",
        font=b,
        fill="#243b32",
    )
    d.text(
        (55, 1000),
        "Printed leg + replaceable saddle. Fit, tip resistance and printer clearance require physical testing.",
        font=b,
        fill="#243b32",
    )
    canvas.save(OUT / "preview.png")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
