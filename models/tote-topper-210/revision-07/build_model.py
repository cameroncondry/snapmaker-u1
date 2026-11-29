"""Tote Topper 210 revision 07. Dimensions are in millimeters."""

import importlib.util
import json
import math
from pathlib import Path
import shutil
import sys

import cadquery as cq

OUT = Path(__file__).resolve().parent
BASELINE = OUT.parent / "revision-06"
sys.path.insert(0, str(BASELINE))

spec = importlib.util.spec_from_file_location(
    "revision_06", BASELINE / "build_model.py"
)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)

from render_preview import render_scene


HEIGHT = prior.HEIGHT
CENTER = prior.CENTER
FLOOR = prior.FLOOR
POST_WIDTH = 44.0
POST_CORNER = 3.0
BASE_HEIGHT = 25.0
BASE_KEY_DEPTH = 14.7
SOCKET_DEPTH = 15.0
TAPER_START = 193.0
TAPER_END = 200.0
SLOT_WIDTH = 3.5
SLOT_DEPTH = 6.0
PIN_Z = 17.5
PIN_WIDTH = 4.0
PIN_GAP = 0.10
PIN_BORE = PIN_WIDTH + 2 * PIN_GAP
PIN_START = -29.5
PIN_END = 35.0
KEEPER_X = 32.0
KEEPER_HOLE = 2.1
AXIS_ORIGIN = (CENTER, CENTER, 0)


def centered_box(x, y, h, z):
    return prior.box(x, y, h, (CENTER, CENTER, z))


def prism(width, height, corner, z):
    return prior.flat_prism(width, height, corner, (CENTER, CENTER, z))


def section_wire(width, corner, z):
    return prism(width, 1, corner, z - 1).faces(">Z").val().outerWire()


def loft(sections):
    wires = [section_wire(*section) for section in sections]
    return cq.Workplane("XY").newObject([cq.Solid.makeLoft(wires, ruled=True)])


def bore():
    # Diamond roof gives the upright foot a 45-degree horizontal hole.
    r = PIN_BORE / math.sqrt(2)
    profile = [
        (CENTER - r, PIN_Z),
        (CENTER, PIN_Z - r),
        (CENTER + r, PIN_Z),
        (CENTER, PIN_Z + r),
    ]
    return (
        cq.Workplane("YZ")
        .workplane(offset=CENTER - 60)
        .polyline(profile)
        .close()
        .extrude(120)
    )


def base_plug():
    return (
        prism(
            prior.POST_KEY_WIDTH,
            BASE_KEY_DEPTH,
            prior.POST_KEY_CORNER,
            BASE_HEIGHT - BASE_KEY_DEPTH,
        )
        .edges("<Z")
        .chamfer(0.5)
    )


def base_socket():
    throat = prism(
        prior.SOCKET_WIDTH,
        SOCKET_DEPTH + 1,
        prior.SOCKET_CORNER,
        BASE_HEIGHT - SOCKET_DEPTH,
    )
    opening = loft(
        [
            (prior.SOCKET_WIDTH, prior.SOCKET_CORNER, BASE_HEIGHT - 0.5),
            (
                prior.SOCKET_WIDTH + 1,
                prior.SOCKET_CORNER + 0.5 * prior.CORNER_OFFSET,
                BASE_HEIGHT,
            ),
        ]
    )
    return throat.union(opening)


def foot():
    pad = prism(110, 7, 12, 0).edges("#Z").chamfer(1)
    pyramid = loft([(64, 4, 7), (POST_WIDTH, POST_CORNER, BASE_HEIGHT)])
    return pad.union(pyramid).cut(base_socket()).cut(bore())


def slot():
    outside = CENTER + POST_WIDTH / 2
    half = SLOT_WIDTH / 2
    floor = outside - SLOT_DEPTH
    # The 45-degree print rotation tips all four rectangular slot walls.
    profile = [
        (outside + 1, CENTER - half),
        (floor, CENTER - half),
        (floor, CENTER + half),
        (outside + 1, CENTER + half),
    ]
    return (
        cq.Workplane("XY")
        .workplane(offset=BASE_HEIGHT)
        .polyline(profile)
        .close()
        .extrude(TAPER_END - BASE_HEIGHT)
    )


def post():
    body = prism(POST_WIDTH, TAPER_START - BASE_HEIGHT, POST_CORNER, BASE_HEIGHT)
    taper = loft([(POST_WIDTH, POST_CORNER, TAPER_START), (32, 2, TAPER_END)])
    # Preserve the entire upper 10 mm from revision 06, including the real shoulder.
    shoulder = prism(32, HEIGHT - FLOOR - TAPER_END, 2, TAPER_END)
    shoulder = shoulder.edges(">Z").chamfer(0.5).union(prior.key(HEIGHT - FLOOR))
    body = body.union(taper).union(shoulder)
    channel = slot()
    for angle in (0, 90, 180, 270):
        body = body.cut(channel.rotate(AXIS_ORIGIN, (CENTER, CENTER, 1), angle))
    return body.union(base_plug()).cut(bore())


def as_printed_side(part):
    diagonal = part.rotate(AXIS_ORIGIN, (CENTER, CENTER, 1), 45)
    tipped = diagonal.rotate(AXIS_ORIGIN, (CENTER, CENTER + 1, 0), -90)
    return tipped.translate((0, 0, -tipped.val().BoundingBox().zmin))


def pin_print():
    # Shaft and handle share a flat first layer. In assembly the shaft rotates
    # to match the diamond passage. The lead is eased at its far end.
    shaft = cq.Workplane("XY").box(
        PIN_END - PIN_START, PIN_WIDTH, PIN_WIDTH, centered=(True, True, False)
    )
    shaft = shaft.edges(">X").chamfer(0.7)
    shaft = shaft.translate(((PIN_END + PIN_START) / 2, 0, 0))
    handle = cq.Workplane("XY").box(4, 8, PIN_WIDTH, centered=(True, True, False))
    fastener = shaft.union(handle.translate((PIN_START - 1.5, 0, 0)))
    keeper = cq.Workplane("XY").center(KEEPER_X, 0).circle(KEEPER_HOLE / 2)
    return fastener.cut(keeper.extrude(PIN_WIDTH))


def pin_installed():
    return (
        pin_print()
        .translate((0, 0, -PIN_WIDTH / 2))
        .rotate((0, 0, 0), (1, 0, 0), 45)
        .translate((CENTER, CENTER, PIN_Z))
    )


def model_parts():
    base = foot()
    upright = post()
    lower_test = upright.intersect(centered_box(50, 50, 31, 10))
    upper_test = upright.intersect(centered_box(50, 50, 27, 183))
    base_test = base.intersect(centered_box(58, 36, 16, 9)).translate((0, 0, -9))
    return {
        "02A-post-top-fit-test-side": as_printed_side(upper_test),
        "02B-post-bottom-and-card-test-side": as_printed_side(lower_test),
        "02C-base-socket-fit-test": base_test,
        "03A-post-side-U1": as_printed_side(upright),
        "03B-base-upright": base,
        "03C-lock-pin": pin_print(),
    }


def main():
    for name in ("00-compact-rim-test", "01-corner-fit-saddle"):
        for ext in (".3mf", ".stl"):
            shutil.copyfile(BASELINE / (name + ext), OUT / (name + ext))

    parts = model_parts()
    prior.OUT = OUT
    results = {
        name: prior.export(name, part, (270, 270, 270)) for name, part in parts.items()
    }

    base = parts["03B-base-upright"]
    upright = post()
    pin = pin_installed()
    saddle = prior.saddle().translate((0, 0, HEIGHT - FLOOR))
    assembly = cq.Assembly(name="Tote Topper 210 revision 07")
    for name, part in [
        ("base", base),
        ("post", upright),
        ("pin", pin),
        ("plate", saddle),
    ]:
        assembly.add(part, name=name)
    assembly.export(str(OUT / "tote-topper-210-assembly.step"))
    results["assembly"] = {
        "rim_seating_height_mm": HEIGHT,
        "top_and_bottom_key_mm": prior.POST_KEY_WIDTH,
        "socket_mm": prior.SOCKET_WIDTH,
        "key_clearance_per_face_mm": round(prior.SIDE_GAP, 3),
        "base_plug_engagement_mm": BASE_KEY_DEPTH,
        "card_slot_width_mm": SLOT_WIDTH,
        "flat_card_capture_depth_mm": SLOT_DEPTH,
        "pin_across_flats_mm": PIN_WIDTH,
        "pin_bore_across_flats_mm": PIN_BORE,
        "pin_keeper_hole_mm": KEEPER_HOLE,
        "physical_fit_and_stability_verified": False,
    }
    (OUT / "validation.json").write_text(json.dumps(results, indent=2) + "\n")

    forest, clay, ivory = (0.25, 0.36, 0.31), (0.94, 0.4, 0.14), (0.85, 0.76, 0.48)
    render_scene(
        [(base, forest), (upright, forest), (pin, ivory), (saddle, clay)],
        OUT / "assembly-preview.png",
        focus=(27, 27, 105),
        scale=3.4,
    )
    render_scene(
        [
            (base, forest),
            (upright.translate((0, 0, 24)), forest),
            (pin.translate((-24, 0, 0)), ivory),
        ],
        OUT / "joint-preview.png",
        focus=(27, 27, 28),
        scale=7.1,
    )
    render_scene(
        [(parts["02B-post-bottom-and-card-test-side"], forest)],
        OUT / "post-grooves-preview.png",
        focus=(1.35, 27, 29),
        scale=9.5,
    )


if __name__ == "__main__":
    main()
