"""Tote Topper 210 revision 08. Dimensions are in millimeters."""

import importlib.util
import json
import math
from pathlib import Path
import shutil
import sys

import cadquery as cq

OUT = Path(__file__).resolve().parent
PLATE_BASELINE = OUT.parent / "revision-06"
sys.path.insert(0, str(PLATE_BASELINE))
spec = importlib.util.spec_from_file_location(
    "revision_06", PLATE_BASELINE / "build_model.py"
)
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)

from render_preview import render_scene


CENTER = prior.CENTER
RIM_Z = prior.HEIGHT
SEAT_Z = RIM_Z - prior.FLOOR
BASE_Z = 25.0
POST_WIDTH = 44.0
BED_CORNER = 12.0
OTHER_CORNERS = 5.0
END_BREAK = 0.5
KEY_WIDTH = prior.POST_KEY_WIDTH
SOCKET_WIDTH = prior.SOCKET_WIDTH
BOTTOM_ENGAGEMENT = 15.0
TOP_ENGAGEMENT = 15.0
LOCATOR_RECESS = 0.5
BOTTOM_SOCKET_DEPTH = 15.5
SLOT_WIDTH = 3.5
SLOT_DEPTH = 6.0
PIN_Z = BASE_Z + 7.5
PIN_WIDTH = 4.0
PIN_BORE = 4.2
PIN_START = -23.5
PIN_END = 33.0
KEEPER_X = 30.0
KEEPER_HOLE = 2.1
CENTER_ORIGIN = (CENTER, CENTER, 0)


def box(x, y, height, z):
    return prior.box(x, y, height, (CENTER, CENTER, z))


def profile(width, corner, bed_corner, z):
    h = width / 2
    points = [
        (-h + bed_corner, -h),
        (h - corner, -h),
        (h, -h + corner),
        (h, h - corner),
        (h - corner, h),
        (-h + corner, h),
        (-h, h - corner),
        (-h, -h + bed_corner),
    ]
    return (
        cq.Workplane("XY")
        .workplane(offset=z)
        .polyline([(CENTER + x, CENTER + y) for x, y in points])
        .close()
        .wire()
        .val()
    )


def key_blank(height, z):
    return prior.flat_prism(
        KEY_WIDTH, height, prior.POST_KEY_CORNER, (CENTER, CENTER, z)
    )


def base_peg():
    return key_blank(BOTTOM_ENGAGEMENT, BASE_Z).edges(">Z").chamfer(END_BREAK)


def locator():
    return (
        key_blank(TOP_ENGAGEMENT + prior.FLOOR - LOCATOR_RECESS, 0)
        .edges("#Z")
        .chamfer(END_BREAK)
    )


def pin_pose(local_part):
    """Orient a part with its local X along the post's bed-to-top diagonal."""
    return local_part.rotate((0, 0, 0), (0, 0, 1), 45).translate(
        (CENTER, CENTER, PIN_Z)
    )


def pin_bore():
    # The bore has a diamond roof when the base is upright. Its axis is
    # vertical in the delivered post orientation so the post needs no bridge.
    r = PIN_BORE / math.sqrt(2)
    local_bore = (
        cq.Workplane("YZ")
        .workplane(offset=-50)
        .polyline([(-r, 0), (0, -r), (r, 0), (0, r)])
        .close()
        .extrude(100)
    )
    return pin_pose(local_bore)


def foot():
    pad = prior.flat_prism(110, 7, 12, (CENTER, CENTER, 0)).edges("#Z").chamfer(1)
    pyramid = cq.Solid.makeLoft(
        [
            profile(64, 7, 15, 7),
            profile(POST_WIDTH, OTHER_CORNERS, BED_CORNER, BASE_Z),
        ],
        ruled=True,
    )
    return pad.union(pyramid).union(base_peg()).cut(pin_bore())


def slots():
    outside = CENTER + POST_WIDTH / 2
    floor = outside - SLOT_DEPTH
    half = SLOT_WIDTH / 2
    lead = 0.4
    # Each edge break tips into either a vertical or upward-facing plane
    # in print orientation. Keep the straight throat behind the lead-in.
    slot_profile = [
        (floor, CENTER - half),
        (outside - lead, CENTER - half),
        (outside, CENTER - half - lead),
        (outside + 1, CENTER - half - lead),
        (outside + 1, CENTER + half + lead),
        (outside, CENTER + half + lead),
        (outside - lead, CENTER + half),
        (floor, CENTER + half),
    ]
    east = (
        cq.Workplane("XY")
        .workplane(offset=BASE_Z)
        .polyline(slot_profile)
        .close()
        .extrude(SEAT_Z - BASE_Z)
    )
    north = east.rotate(CENTER_ORIGIN, (CENTER, CENTER, 1), 90)
    return east.union(north)


def post():
    outline = profile(POST_WIDTH, OTHER_CORNERS, BED_CORNER, BASE_Z)
    body = (
        cq.Workplane("XY")
        .add(outline)
        .toPending()
        .extrude(SEAT_Z - BASE_Z)
        .edges("#Z")
        .chamfer(END_BREAK)
    )
    # Full square rather than a flat-tipped octagon makes the socket
    # close continuously at 45 degrees in its delivered print orientation.
    lower_socket = box(SOCKET_WIDTH, SOCKET_WIDTH, BOTTOM_SOCKET_DEPTH, BASE_Z)
    upper_socket = box(
        SOCKET_WIDTH, SOCKET_WIDTH, TOP_ENGAGEMENT, SEAT_Z - TOP_ENGAGEMENT
    )
    return body.cut(lower_socket).cut(upper_socket).cut(slots()).cut(pin_bore())


def as_printed_side(part):
    diagonal = part.rotate(CENTER_ORIGIN, (CENTER, CENTER, 1), -45)
    tipped = diagonal.rotate(CENTER_ORIGIN, (CENTER, CENTER + 1, 0), -90)
    return tipped.translate((0, 0, -tipped.val().BoundingBox().zmin))


def pin_print():
    length = PIN_END - PIN_START
    shaft = cq.Workplane("XY").box(
        length, PIN_WIDTH, PIN_WIDTH, centered=(True, True, False)
    )
    shaft = shaft.edges(">X").chamfer(0.7).translate(((PIN_START + PIN_END) / 2, 0, 0))
    handle = cq.Workplane("XY").box(4, 8, PIN_WIDTH, centered=(True, True, False))
    handle = handle.edges("|Z").chamfer(0.6).translate((PIN_START - 1.5, 0, 0))
    keeper = (
        cq.Workplane("XY")
        .center(KEEPER_X, 0)
        .circle(KEEPER_HOLE / 2)
        .extrude(PIN_WIDTH)
    )
    return shaft.union(handle).cut(keeper)


def pin_installed():
    local_pin = (
        pin_print().translate((0, 0, -PIN_WIDTH / 2)).rotate((0, 0, 0), (1, 0, 0), 45)
    )
    return pin_pose(local_pin)


def model_parts():
    base = foot()
    upright = post()
    sample_length = 32.0
    lower = upright.intersect(box(50, 50, sample_length, BASE_Z))
    upper = upright.intersect(box(50, 50, sample_length, SEAT_Z - sample_length))
    base_test = base.intersect(box(56, 56, 22, 20)).translate((0, 0, -20))
    return {
        "02A-upper-post-coupon-side": as_printed_side(upper),
        "02B-lower-post-and-card-coupon-side": as_printed_side(lower),
        "02C-base-peg-coupon-upright": base_test,
        "03A-post-side-U1": as_printed_side(upright),
        "03B-base-upright": base,
        "03C-lock-pin": pin_print(),
        "03D-plate-locator-upright": locator(),
    }


def assembly_parts():
    return {
        "base": foot(),
        "post": post(),
        "pin": pin_installed(),
        "locator": locator().translate((0, 0, SEAT_Z - TOP_ENGAGEMENT)),
        "plate": prior.saddle().translate((0, 0, SEAT_Z)),
    }


def main():
    for name in ("00-compact-rim-test", "01-corner-fit-saddle"):
        for ext in (".3mf", ".stl"):
            shutil.copyfile(PLATE_BASELINE / (name + ext), OUT / (name + ext))

    parts = model_parts()
    prior.OUT = OUT
    metrics = {
        name: prior.export(name, part, (270, 270, 270)) for name, part in parts.items()
    }
    assembly = cq.Assembly(name="Tote Topper 210 revision 08")
    assembled = assembly_parts()
    for name, part in assembled.items():
        assembly.add(part, name=name)
    assembly.export(str(OUT / "tote-topper-210-assembly.step"))
    metrics["assembly"] = {
        "rim_seating_height_mm": RIM_Z,
        "post_length_mm": SEAT_Z - BASE_Z,
        "bed_contact_width_mm": round(BED_CORNER * math.sqrt(2), 3),
        "key_mm": KEY_WIDTH,
        "top_locator_recess_below_rim_plane_mm": LOCATOR_RECESS,
        "socket_mm": SOCKET_WIDTH,
        "clearance_per_flat_face_mm": round((SOCKET_WIDTH - KEY_WIDTH) / 2, 2),
        "card_slot_count": 2,
        "card_slot_width_mm": SLOT_WIDTH,
        "card_slot_depth_mm": SLOT_DEPTH,
        "card_slot_to_socket_wall_mm": (POST_WIDTH - SOCKET_WIDTH) / 2 - SLOT_DEPTH,
        "bed_corner_to_socket_wall_mm": round(
            (POST_WIDTH - BED_CORNER - SOCKET_WIDTH) / math.sqrt(2), 3
        ),
        "physical_fit_and_stability_verified": False,
    }
    (OUT / "validation.json").write_text(json.dumps(metrics, indent=2) + "\n")

    forest, clay, gold = (0.25, 0.36, 0.31), (0.94, 0.4, 0.14), (0.85, 0.76, 0.48)
    color = {
        "base": forest,
        "post": forest,
        "pin": gold,
        "locator": gold,
        "plate": clay,
    }
    render_scene(
        [(part, color[name]) for name, part in assembled.items()],
        OUT / "assembly-preview.png",
        focus=(27, 27, 110),
        scale=3.15,
    )
    render_scene(
        [
            (assembled["base"], forest),
            (post().intersect(box(50, 50, 33, BASE_Z)).translate((0, 0, 22)), forest),
            (assembled["pin"].translate((-23, -23, 0)), gold),
        ],
        OUT / "base-joint-preview.png",
        focus=(24, 24, 40),
        scale=6.4,
    )
    render_scene(
        [
            (post().intersect(box(50, 50, 35, SEAT_Z - 35)), forest),
            (assembled["locator"].translate((0, 0, 20)), gold),
            (assembled["plate"].translate((0, 0, 43)), clay),
        ],
        OUT / "top-joint-preview.png",
        focus=(30, 32, 211),
        scale=6.8,
    )
    render_scene(
        [(parts["02B-lower-post-and-card-coupon-side"], forest)],
        OUT / "side-print-preview.png",
        focus=(-14, 27, 25),
        scale=9.4,
    )


if __name__ == "__main__":
    main()
