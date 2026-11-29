"""Revision 10 production joint. Assembly coordinates in millimeters, Z up."""

from pathlib import Path
import sys
import cadquery as cq

OUT = Path(__file__).resolve().parent
R09 = OUT.parents[1] / "revision-09"
sys.path.insert(0, str(R09))
import design as previous

C = previous.C
SEAT = previous.BASE_Z
TOP = previous.SEAT_Z
KEY_BOTTOM = 6.0
KEY_TOP = 49.0
FOOT_PIN_Z = 16.0
LEG_PIN_Z = KEY_BOTTOM + KEY_TOP - FOOT_PIN_Z
SHAFT_BORE = 4.80
BARB_RISE = 0.38
FITS = {"0p00": 0.0, "0p10": 0.10}


def top_key(clearance):
    return (
        previous.key(clearance, previous.r8.prior.SOCKET_CORNER, 0, 19.5)
        .edges("#Z")
        .chamfer(0.45)
    )


def at_pin(local, z):
    return previous.pin_frame(local).translate((0, 0, z - previous.PIN_Z))


def housing_bore(z):
    return previous.pin_cutter(previous.Fit()).translate((0, 0, z - previous.PIN_Z))


def leg():
    body = previous.loft(
        [
            previous.ring(w, z)
            for w, z in (
                (previous.POST - 0.8, SEAT),
                (previous.POST, SEAT + 0.4),
                (previous.POST, TOP - 0.4),
                (previous.POST - 0.8, TOP),
            )
        ]
    )
    return (
        body.cut(previous.slots())
        .cut(previous.socket(SEAT, previous.ENGAGE + 0.5, False))
        .cut(previous.socket(TOP - previous.UPPER_DEPTH, previous.UPPER_DEPTH, True))
        .cut(housing_bore(LEG_PIN_Z))
    )


def foot():
    pad = previous.r8.prior.flat_prism(80, 3.6, 8, (C, C, 0)).edges("#Z").chamfer(0.55)
    pedestal = previous.loft(
        [
            previous.ring(w, z)
            for w, z in (
                (54, 3.6),
                (52.4, 4.4),
                (previous.POST, 10.25),
                (previous.POST, SEAT - 0.4),
                (previous.POST - 0.8, SEAT),
            )
        ]
    )
    # Seat the loose insert on the pocket floor to register the first pin by hand.
    # The leg's blind socket provides the axial relief above the insert.
    floor = KEY_BOTTOM
    return (
        pad.union(pedestal)
        .cut(previous.socket(floor, SEAT - floor, True))
        .cut(housing_bore(FOOT_PIN_Z))
    )


def bottom_key(clearance):
    """Uniform double-ended insert. Retaining throats stay inside the replaceable part."""
    blank = (
        previous.key(clearance, previous.PEG_CORNER, KEY_BOTTOM, KEY_TOP - KEY_BOTTOM)
        .edges("#Z")
        .chamfer(0.5)
    )
    # At each mouth the barb can relax fully. A half-turn of the insert is valid.
    relief = 2 * (SHAFT_BORE / 2 - clearance + BARB_RISE + 0.30)
    stations = [
        (-16, relief, SHAFT_BORE),
        (-9.75, relief, SHAFT_BORE),
        (-9.45, SHAFT_BORE, SHAFT_BORE),
        (9.45, SHAFT_BORE, SHAFT_BORE),
        (9.75, relief, SHAFT_BORE),
        (16, relief, SHAFT_BORE),
    ]
    for z in (FOOT_PIN_Z, LEG_PIN_Z):
        bore = at_pin(previous.passage(stations), z)
        blank = blank.cut(bore.union(bore.rotate((C, C, 0), (C, C, 1), 180)))
    return blank


def pin(clearance):
    width = SHAFT_BORE - 2 * clearance
    half = width / 2
    stop = previous.HEAD_STOP
    # Both sizes share the head stop and flush outer face. Only the shaft, ramps
    # and thickness follow the fit. The slot lets the barbs pass the inner throat.
    side = [
        (-20.25, -3.98),
        (-19.83, -4.4),
        (stop, -4.4),
        (stop, -half),
        (9.9, -half),
        (11.6, -half - BARB_RISE),
        (13.4, -half - BARB_RISE),
        (16, -half),
        (19.85, -half),
        (19.95, -half + 0.1),
    ]
    outline = side + [(x, -y) for x, y in reversed(side)]
    body = (
        cq.Workplane("XY")
        .polyline(outline)
        .close()
        .extrude(width)
        .edges("#Z")
        .chamfer(0.15)
    )
    bevel = (
        cq.Workplane("XZ")
        .polyline([(stop - 0.28, 0), (stop, 0), (stop, 0.28)])
        .close()
        .extrude(6, both=True)
    )
    bevel = bevel.union(bevel.mirror("XY", (0, 0, half)))
    body = body.cut(bevel.cut(cq.Workplane("XY").box(50, width, 12)))
    root = previous.FLEX_ROOT
    slot = [
        (root, -0.65),
        (15, -0.65),
        (20, -0.69),
        (21, -0.69),
        (21, 0.69),
        (20, 0.69),
        (15, 0.65),
        (root, 0.65),
    ]
    slit = cq.Workplane("XY").polyline(slot).close().extrude(width)
    end = cq.Workplane("XY").center(root, 0).circle(0.74).extrude(width)
    return body.cut(slit.union(end))


def installed_pin(clearance, z):
    return at_pin(pin(clearance).translate((0, 0, -SHAFT_BORE / 2 + clearance)), z)


def assembled(common, clearance):
    return dict(
        **common,
        upper_key=top_key(clearance).translate((0, 0, TOP - previous.UPPER_DEPTH)),
        bottom_key=bottom_key(clearance),
        foot_pin=installed_pin(clearance, FOOT_PIN_Z),
        leg_pin=installed_pin(clearance, LEG_PIN_Z)
    )


def common_parts():
    return dict(
        plate=previous.r8.prior.saddle().translate((0, 0, TOP)), leg=leg(), foot=foot()
    )
