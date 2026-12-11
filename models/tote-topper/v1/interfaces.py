from dataclasses import dataclass
from math import sqrt, hypot
import cadquery as cq
import placement as r8

C = r8.CENTER

POST = 40.5

BASE_Z = 25.0

SEAT_Z = 205.0

PIN_Z = 33.0

SOCKET = r8.prior.SOCKET_WIDTH

ENGAGE = 24.0

UPPER_DEPTH = 15.0

FLOOR_RELIEF = 0.50

RIM_RECESS = 0.50

SLOT = 3.50

SLOT_DEPTH = 6.0

PIN = 4.80

THROAT_END = 9.50

HEAD_STOP = -18.64

TIP_HALF = 3.0

FLEX_ROOT = -7.0

PEG_CORNER = 8.6


@dataclass(frozen=True)
class Fit:
    """Per-face clearances. All male key widths reference the fixed 24.50 mm sockets."""

    lower: float = 0.10
    upper_post: float = 0.10
    plate: float = 0.10
    pin: float = 0.15
    head: float = 0.20
    pocket: float = 0.30


def ring(width, z):
    """Ease six ridges; keep the two ends of the bed flat rising at 45 degrees."""
    h = width / 2
    f = h * (sqrt(2) - 1)
    points = [(-f, -h), (f, -h), (h, -f), (h, f), (f, h), (-f, h), (-h, f), (-h, -f)]
    vertices = []
    for i, (x, y) in enumerate(points):
        if i in (0, 7):
            vertices.append((C + x, C + y))
            continue
        for nx, ny in (points[i - 1], points[(i + 1) % 8]):
            length = hypot(nx - x, ny - y)
            vertices.append(
                (C + x + 0.35 * (nx - x) / length, C + y + 0.35 * (ny - y) / length)
            )
    return cq.Workplane("XY").workplane(offset=z).polyline(vertices).close().val()


def loft(rings):
    return cq.Workplane(obj=cq.Solid.makeLoft(rings, ruled=True))


def key(width_gap, corner, z, height):
    return r8.prior.flat_prism(
        SOCKET - 2 * width_gap, height, corner - (2 - sqrt(2)) * width_gap, (C, C, z)
    )


def slots():
    h = POST / 2
    floor = h - SLOT_DEPTH
    w = SLOT / 2
    pts = [
        (floor, -w + 0.3),
        (floor + 0.3, -w),
        (h - 0.4, -w),
        (h, -w - 0.4),
        (h + 1, -w - 0.4),
        (h + 1, w + 0.4),
        (h, w + 0.4),
        (h - 0.4, w),
        (floor + 0.3, w),
        (floor, w - 0.3),
    ]
    cut = (
        cq.Workplane("XY")
        .workplane(offset=BASE_Z - 1)
        .polyline([(C + x, C + y) for x, y in pts])
        .close()
        .extrude(SEAT_Z - BASE_Z + 2)
    )
    return cut.union(cut.rotate((C, C, 0), (C, C, 1), 90))


def pin_frame(part):
    # Head is on the NE diagonal, upward when the leg lies on its SW facet.
    return (
        part.rotate((0, 0, 0), (1, 0, 0), 45)
        .rotate((0, 0, 0), (0, 0, 1), 225)
        .translate((C, C, PIN_Z))
    )


def passage(stations):
    """Ruled rectangular sections; the roll in pin_frame gives the upright peg a diamond roof."""
    rings = [
        cq.Workplane("YZ").workplane(offset=x).rect(w, h).val() for x, w, h in stations
    ]
    return loft(rings)


def pin_cutter(fit):
    b = PIN + 2 * fit.pin
    head = 8.8 + 2 * fit.head
    opening = 2 * (TIP_HALF + fit.pocket)
    passage_cut = passage(
        [
            (-24, head + 1, b + 1),
            (-POST / 2, head + 0.6, b + 0.6),
            (-POST / 2 + 0.3, head, b),
            (HEAD_STOP - 0.28, head, b),
            (HEAD_STOP, head, b - 0.56),
        ]
    )
    path = passage([(-24, b, b), (THROAT_END, b, b)])
    # Recess extends into the peg. Opening a short transition avoids a square lip.
    relief = passage(
        [
            (THROAT_END - 0.05, b, b),
            (THROAT_END + 0.25, opening, b),
            (14.2, opening, b),
            (16.5, b, b),
            (POST / 2 - 0.35, b, b),
            (POST / 2, b + 0.7, b + 0.7),
            (23, b + 0.7, b + 0.7),
        ]
    )
    # A thin flat blade can get behind one wing of the head from the same side.
    notch = (
        cq.Workplane("XY").box(6, 4.5, 2.4).translate((HEAD_STOP + 0.60 - 3, 4.45, 0))
    )
    return pin_frame(path.union(relief).union(passage_cut).union(notch))


def socket(z, depth, from_top):
    bottom = r8.box(SOCKET, SOCKET, depth, z)
    # Entry bevel follows a square profile and retains the measured straight throat.
    entry = z + depth if from_top else z
    inner = entry - 0.4 if from_top else entry + 0.4
    rings = [
        cq.Workplane("XY").workplane(offset=h).center(C, C).rect(w, w).val()
        for h, w in sorted([(entry, SOCKET + 0.8), (inner, SOCKET)])
    ]
    return bottom.union(loft(rings))
