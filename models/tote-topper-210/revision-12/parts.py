"""Revision 12 service tool, larger key lead-ins, and gradual pin withdrawal ramps."""

from pathlib import Path
import sys
import cadquery as cq

OUT = Path(__file__).resolve().parent
BASE = OUT.parent / "revision-11"
WORK = OUT.parents[2] / ".tmp/tote-r12"
sys.path.insert(0, str(BASE))
import joint as r11

r10, cad = r11.r10, r11.cad
TOP_BEVEL = 0.90
BOTTOM_BEVEL = 1.00
NOSE = 3.90
REACH = 29.5
STROKE = 27.0


def top_key(gap):
    envelope = cad.key(gap, cad.r8.prior.SOCKET_CORNER, 0, r11.KEY_HEIGHT)
    return r11.top_key(gap).intersect(envelope.edges("#Z").chamfer(TOP_BEVEL))


def bottom_key(gap):
    height = r10.KEY_TOP - r10.KEY_BOTTOM
    envelope = cad.key(gap, cad.PEG_CORNER, r10.KEY_BOTTOM, height)
    return r10.bottom_key(gap).intersect(envelope.edges("#Z").chamfer(BOTTOM_BEVEL))


def pin(gap):
    width = r10.SHAFT_BORE - 2 * gap
    half = width / 2
    # Clip only the withdrawal flank of each barb. The head, split tips, peak
    # and forward ramps come from the tested pin. Match its 0.15 mm edge break.
    side = [
        (-22, 6),
        (8.9, 6),
        (9.9, half),
        (13.2, half + r10.BARB_RISE),
        (14, half + 0.8),
        (22, half + 0.8),
    ]
    mask = (
        cq.Workplane("XY")
        .polyline(side + [(x, -y) for x, y in reversed(side)])
        .close()
        .extrude(width)
        .edges("#Z")
        .chamfer(0.15)
    )
    return r10.pin(gap).intersect(mask)


def pusher():
    # The narrow square nose spans both fingers. Keep the broad thumb pad
    # coplanar with the nose so the entire print rests on a single face.
    half = NOSE / 2
    side = [
        (0, half - 0.15),
        (0.15, half),
        (REACH, half),
        (REACH + 2.8, 5.8),
        (REACH + 5, 7),
        (REACH + 30, 7),
        (REACH + 32, 5),
    ]
    return (
        cq.Workplane("XY")
        .polyline(side + [(x, -y) for x, y in reversed(side)])
        .close()
        .extrude(NOSE)
        .edges("#Z")
        .chamfer(0.20)
    )


def printable():
    yield "common", "pin-pusher", pusher()
    for label, gap in r10.FITS.items():
        for name, part in (
            ("top-key", top_key(gap)),
            ("bottom-key", bottom_key(gap).translate((0, 0, -r10.KEY_BOTTOM))),
            ("pin", pin(gap)),
        ):
            yield "fit-" + label, f"{name}-{label}", part
