"""Tote Topper 210: fit-first fully printed supports. Millimeters, Z up."""

from pathlib import Path
import json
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
KEY = 24.0
KEY_CLEARANCE = 0.5
FLOOR = 5.0


def box(x, y, z, at):
    return cq.Workplane("XY").box(x, y, z, centered=(True, True, False)).translate(at)


def rounded_prism(width, height, radius, at):
    return box(width, width, height, at).edges("|Z").fillet(radius)


def guides(length, y_end):
    # One extruded profile per wall: brace and upright share the same end faces.
    # The 6 mm wall and broad triangular buttress put load into the floor, not a thin fin.
    left = [
        (-11, 4.8),
        (0, 4.8),
        (0, 16),
        (-1, 17),
        (-5.4, 17),
        (-6, 16.4),
        (-6, 14),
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
        g = g.edges("|Z").fillet(1.2)
        result = g if result is None else result.union(g)
    # Remove material at both entrances; the central fitted throat stays unchanged.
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


def compact_coupon():
    floor = box(CHANNEL + 24, 20, FLOOR, (CHANNEL / 2, 0, 0))
    floor = floor.edges("|Z").fillet(2).edges("#Z").chamfer(0.5)
    return floor.union(guides(18, 9))


def saddle():
    # Straight contact stations avoid assuming the tote's unknown corner radius.
    outline = [(-12, -12), (90, -12), (90, 31), (31, 90), (-12, 90)]
    p = cq.Workplane("XY").polyline(outline).close().extrude(FLOOR)
    p = p.edges("|Z").fillet(0.8)
    guide = guides(30, 90)
    p = p.union(guide).union(guide.rotate((0, 0, 0), (0, 0, 1), 90).mirror("YZ"))
    # Finish the unified solid, so the flush walls do not overhang a plate chamfer.
    p = p.edges("<Z").chamfer(0.5)
    hole = rounded_prism(KEY + KEY_CLEARANCE, 7, 2.25, (CENTER, CENTER, -1))
    p = p.cut(hole)
    # Offset rounded outlines keep 0.25 mm clearance per side and at corners.
    lower = (
        rounded_prism(25.5, 1, 2.75, (CENTER, CENTER, -1)).faces(">Z").val().outerWire()
    )
    upper = (
        rounded_prism(24.5, 1, 2.25, (CENTER, CENTER, -0.5))
        .faces(">Z")
        .val()
        .outerWire()
    )
    lead = cq.Solid.makeLoft([lower, upper])
    return p.cut(lead)


def leg():
    foot = (
        box(110, 110, 7, (CENTER, CENTER, 0))
        .edges("|Z")
        .fillet(12)
        .edges("#Z")
        .chamfer(1)
    )
    post = box(32, 32, HEIGHT - FLOOR - 7, (CENTER, CENTER, 7)).edges("|Z").fillet(2)
    gusset = (
        cq.Workplane("XY")
        .workplane(offset=7)
        .center(CENTER, CENTER)
        .rect(64, 64)
        .workplane(offset=18)
        .rect(32, 32)
        .loft()
    )
    key = (
        box(KEY, KEY, FLOOR, (CENTER, CENTER, HEIGHT - FLOOR))
        .edges("|Z")
        .fillet(2)
        .edges(">Z")
        .chamfer(0.5)
    )
    p = foot.union(post).union(gusset).union(key)
    # Reserved keyhole mounts on two outward-facing sides. Panels are not generated.
    for z in [65, 155]:
        cut = (
            cq.Workplane("XZ")
            .center(CENTER, z)
            .circle(4)
            .extrude(6, both=True)
            .union(
                cq.Workplane("XZ")
                .center(CENTER, z + 4)
                .rect(4.4, 8)
                .extrude(6, both=True)
            )
        )
        cut = cut.translate((0, CENTER - 16, 0))
        p = p.cut(cut)
        pocket = box(9, 7, 16, (CENTER, CENTER - 10.5, z - 5))
        p = p.cut(pocket).cut(
            pocket.rotate((CENTER, CENTER, 0), (CENTER, CENTER, 1), -90)
        )
        p = p.cut(cut.rotate((CENTER, CENTER, 0), (CENTER, CENTER, 1), -90))
    return p


def shim(t):
    p = box(29, 12, t, (0, 0, 0)).union(box(9, 12, 2, (19, 0, 0)))
    return p.cut(
        cq.Workplane("XY")
        .workplane(offset=2)
        .center(19, 0)
        .text(str(t), 3, -0.3, font="Arial")
    )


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
    stub = box(45, 45, 5, (CENTER, CENTER, 0)).edges("|Z").fillet(3)
    stub = stub.union(
        box(KEY, KEY, 5, (CENTER, CENTER, 5))
        .edges("|Z")
        .fillet(2)
        .edges(">Z")
        .chamfer(0.5)
    )
    parts = {
        "00-compact-rim-test": compact_coupon(),
        "01-corner-fit-saddle": s,
        "02-post-key-fit-test": stub,
        "03-leg-U1-print-four": l,
    }
    for t in [0.2, 0.4, 0.6]:
        parts[f"shim-{t:.1f}mm"] = shim(t)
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
        "key_total_clearance_mm": KEY_CLEARANCE,
        "rim_channel_width_mm": CHANNEL,
        "rim_wall_height_mm": 12,
        "rim_wall_thickness_mm": 6,
        "external_buttress_height_above_seat_mm": 9,
        "physical_fit_tested": False,
        "baseline_compact_fit": "User reports nearly perfect fit and manual strength test passed; revision 02 not physically tested",
        "load_and_tip_testing_complete": False,
        "panels_and_cross_bracing_included": False,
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
    canvas = Image.new("RGB", (2000, 1060), (247, 245, 250))
    d = ImageDraw.Draw(canvas)
    font = "/System/Library/Fonts/Helvetica.ttc"
    h = ImageFont.truetype(font, 34)
    b = ImageFont.truetype(font, 23)
    d.text((55, 25), "TOTE TOPPER 210 / REVISION 02", font=h, fill="#243b32")
    for i, n in enumerate(["_leg.png", "_fit.png"]):
        canvas.paste(Image.open(OUT / n), (i * 1000, 95))
        (OUT / n).unlink()
    d.text((60, 82), "210 mm rim rest / 110 mm broad foot", font=b, fill="#243b32")
    d.text(
        (1040, 82),
        "Full corner saddle / after compact rim test",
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
