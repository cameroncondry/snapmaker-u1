"""Revision 11 adds a removable pin below the existing plate seat. Units are mm."""

from math import sqrt
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
BASE = OUT.parent / "revision-10" / "production"
sys.path.insert(0, str(BASE))
import model as r10

cad = r10.previous
C = r10.C
TOP = r10.TOP
WORK = OUT.parents[2] / ".tmp/tote-r11"
PLATE_ENGAGEMENT = 4.5
POST_ENGAGEMENT = 21.5
KEY_HEIGHT = POST_ENGAGEMENT + PLATE_ENGAGEMENT
KEY_FLOOR = TOP - POST_ENGAGEMENT
PIN_Z = KEY_FLOOR + KEY_HEIGHT / 2


def top_key(gap):
    blank = cad.key(gap, cad.r8.prior.SOCKET_CORNER, 0, KEY_HEIGHT)
    blank = blank.edges("#Z").chamfer(0.45)
    # Give the diamond opening one continuous face at each exit. At full key
    # width it would straddle two sharp ridges at the original small corners.
    half_height = KEY_HEIGHT / 2
    land = (cad.SOCKET - 7.8) / sqrt(2) - gap
    bevel = 5.0
    band = 4.0
    outline = [
        (land + bevel, half_height - band - bevel),
        (land, half_height - band),
        (land, half_height + band),
        (land + bevel, half_height + band + bevel),
        (25, half_height + band + bevel),
        (25, half_height - band - bevel),
    ]
    entry = (
        r10.cq.Workplane("XZ")
        .polyline(outline)
        .close()
        .extrude(25, both=True)
        .rotate((0, 0, 0), (0, 0, 1), 45)
        .translate((C, C, 0))
    )
    blank = blank.cut(entry.union(entry.rotate((C, C, 0), (C, C, 1), 180)))
    # Both mouths accept the relaxed spring tips after an end-for-end flip.
    throat = r10.SHAFT_BORE
    mouth = throat - 2 * gap + 2 * (r10.BARB_RISE + 0.30)
    stations = [
        (-20, mouth, throat),
        (-9.75, mouth, throat),
        (-9.45, throat, throat),
        (9.45, throat, throat),
        (9.75, mouth, throat),
        (20, mouth, throat),
    ]
    bore = r10.at_pin(cad.passage(stations), KEY_HEIGHT / 2)
    return blank.cut(bore.union(bore.rotate((C, C, 0), (C, C, 1), 180)))


def leg():
    return (
        r10.leg()
        .cut(cad.socket(KEY_FLOOR, POST_ENGAGEMENT, True))
        .cut(r10.housing_bore(PIN_Z))
    )


def upper_coupon(post):
    return post.intersect(cad.r8.box(50, 50, 28, TOP - 28))


def assembly(post, gap):
    parts = r10.assembled(
        dict(
            plate=cad.r8.prior.saddle().translate((0, 0, TOP)),
            leg=post,
            foot=r10.foot(),
        ),
        gap,
    )
    parts["upper_key"] = top_key(gap).translate((0, 0, KEY_FLOOR))
    parts["top_pin"] = r10.installed_pin(gap, PIN_Z)
    return parts
