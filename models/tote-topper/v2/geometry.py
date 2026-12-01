"""Tote Topper V2. Local receiver axis is at (0,0); tabletop Z is zero."""

from math import sqrt
import cadquery as cq

SEAT = 210.0
SLAB = 3.6
GROUP = 25.2
HALF = GROUP / 2
PIN_Z = HALF / 2
POST = 34.8
KEY = 16.0
LENGTH = SEAT - SLAB - GROUP
CENTER = 35.0
PANEL = 27.0 - CENTER
PANELS = {"amazon": (2.75, 3.0), "spool": (1.75, 2.0)}
FITS = {"snug": 0.10, "loose": 0.20}
TOOL_W = 3.5


def octagon(w):
    r = w / 2
    a = r * (sqrt(2) - 1)
    return [(-a, -r), (a, -r), (r, -a), (r, a), (a, r), (-a, r), (-r, a), (-r, -a)]


def wire(points, z):
    return cq.Workplane("XY").workplane(offset=z).polyline(points).close().val()


def loft(stations):
    return cq.Workplane(
        obj=cq.Solid.makeLoft([wire(p, z) for z, p in stations], ruled=True)
    )


def octloft(stations):
    return loft([(z, octagon(w)) for z, w in stations])


def prism(points, h, z=0):
    return cq.Workplane("XY").workplane(offset=z).polyline(points).close().extrude(h)


def relieved_solid(points, h, z=0, bevel=0.35):
    return prism(points, h, z).edges("#Z").chamfer(bevel)


def rail_body(width, height, z=0, bevel=0.35, vent_stop=False):
    # Both groove floors lie on the outside of the continuous octagonal core.
    # The broad common back joins the solid face behind the finger roots.
    r = POST / 2
    h = width / 2
    reach = 3.8
    side = [
        (r - 4, -h - 5.4),
        (r - 0.4, -h - 5.4),
        (r + reach, -h - 3.6),
        (r + reach, -h - 0.45),
        (r + reach - 0.45, -h),
        (r + 0.45, -h),
        (r, -h + 0.45),
    ]
    face = side + [(x, -y) for x, y in reversed(side)]
    if vent_stop:
        face = [
            (r - 4, -h - 5.4),
            (r - 0.4, -h - 5.4),
            (r + reach, -h - 3.6),
            (r + reach, h + 3.6),
            (r - 0.4, h + 5.4),
            (r - 4, h + 5.4),
        ]
    a = [(x, y + PANEL) for x, y in face]
    part = (
        prism(octagon(POST), height, z)
        .union(prism(a, height, z))
        .union(prism([(y, x) for x, y in a], height, z))
    )
    return part.edges("#Z").chamfer(bevel)


def key_wire(width, vault=False):
    # Broader faces at the two pin mouths avoid small breakout wedges.
    r = width / 2
    a = r * (sqrt(2) - 1)
    b = a - 1.1 * sqrt(2)
    points = [(-b, -r), (a, -r), (r, -a)]
    points += [(r, r)] if vault else [(r, b), (b, r)]
    return points + [(-a, r), (-r, a), (-r, -b)]


def key_loft(stations, vault=False):
    return loft([(z, key_wire(w, vault)) for z, w in stations])


def socket(z, up, vault=False):
    # 0.20 mm axial tip relief. Chamfer changes only the first 0.5 mm.
    if up:
        stations = [(z, KEY + 1), (z + 0.5, KEY), (z + HALF + 0.20, KEY)]
    else:
        stations = [(z - HALF - 0.20, KEY), (z - 0.5, KEY), (z, KEY + 1)]
    return key_loft(stations, vault)


def bore(stations, z):
    # Vertical side flats define detent width. Sloping roofs print upright.
    rings = []
    for x, w, r in stations:
        a = w / 2
        shape = [(-a, -r + a), (0, -r), (a, -r + a), (a, r - a), (0, r), (-a, r - a)]
        rings.append(
            cq.Workplane("YZ").workplane(offset=x).polyline(shape).close().val()
        )
    return frame(cq.Workplane(obj=cq.Solid.makeLoft(rings, ruled=True)), z)


def frame(part, z):
    return part.rotate((0, 0, 0), (0, 0, 1), 225).translate((0, 0, z))


def guide(z):
    # Fixed pass-through accommodates the largest relaxed centre detent.
    h = POST / 2
    return bore(
        [
            (-h - 2, 6.65, 4.74),
            (-h, 6.65, 4.74),
            (-h + 0.35, 6.50, 4.72),
            (-h + 1.65, 6.50, 4.72),
            (-h + 1.65 + 0.01, 5.65, 4.34),
            (h - 0.35, 5.65, 4.34),
            (h, 6.00, 4.69),
            (h + 2, 6.00, 4.69),
        ],
        z,
    )


def key(gap):
    width = KEY - 2 * gap
    k = key_loft(
        [(0, width - 1.8), (0.9, width), (GROUP - 0.9, width), (GROUP, width - 1.8)]
    )
    for z in (PIN_Z, GROUP - PIN_Z):
        k = k.cut(
            bore(
                [
                    (-10, 4.8, 4.35),
                    (-3.25, 4.8, 4.35),
                    (-2.40, 5.56, 4.62),
                    (2.4, 5.56, 4.62),
                    (3.25, 4.8, 4.35),
                    (10, 4.8, 4.35),
                ],
                z,
            )
        )
    return k


def pin(gap):
    a = 2.4 - gap
    side = [
        (-17.4, 2.88),
        (-17.12, 3.12),
        (-15.90, 3.12),
        (-15.90, a),
        (-3.1, a),
        (-1.05, a + 0.33),
        (1.05, a + 0.33),
        (3.1, a),
        (16.65, a),
        (17.15, a - 0.05),
    ]
    p = relieved_solid(side + [(x, -y) for x, y in reversed(side)], SLAB, bevel=0.23)
    root = -13.6
    slit = prism(
        [
            (root, -0.57),
            (-1, -0.57),
            (17.6, -0.65),
            (18, -0.65),
            (18, 0.65),
            (17.6, 0.65),
            (-1, 0.57),
            (root, 0.57),
        ],
        SLAB,
    )
    return p.cut(
        slit.union(cq.Workplane("XY").center(root, 0).circle(0.65).extrude(SLAB))
    )


def pusher():
    a = TOOL_W / 2
    side = [
        (0, a - 0.16),
        (0.16, a),
        (22, a),
        (26, 5.9),
        (28, 6.5),
        (49, 6.5),
        (51, 4.5),
    ]
    return relieved_solid(side + [(x, -y) for x, y in reversed(side)], 3.0, bevel=0.18)


def leg(width, h=LENGTH, coupon=False):
    # Keep a continuous section behind both guides. The slicer fills the middle
    # at the owner's density without adding perimeters around a hollow core.
    shell = rail_body(width, h, bevel=0.4)
    shell = shell.cut(socket(0, True, True)).cut(guide(PIN_Z))
    if not coupon:
        shell = shell.cut(socket(h, False, True)).cut(guide(h - PIN_Z))
    return shell


def side_print(s):
    s = s.rotate((0, 0, 0), (0, 0, 1), -45).rotate((0, 0, 0), (0, 1, 0), -90)
    return s.translate((0, 0, -s.val().BoundingBox().zmin))


def gap_cut(width, height, z):
    # Cut matching, open-ended tracks into the flared pedestal or through the plate.
    a = width / 2
    r = POST / 2
    p = [
        (r, PANEL - a + 0.45),
        (r + 0.45, PANEL - a),
        (90, PANEL - a),
        (90, PANEL + a),
        (r + 0.45, PANEL + a),
        (r, PANEL + a - 0.45),
    ]
    cut = prism(p, height, z)
    return cut.union(prism([(y, x) for x, y in p], height, z))


def foot(width=None):
    sole = relieved_solid(
        [
            (-36, -40),
            (36, -40),
            (40, -36),
            (40, 36),
            (36, 40),
            (-36, 40),
            (-40, 36),
            (-40, -36),
        ],
        SLAB,
        bevel=0.50,
    )
    tower = octloft(
        [(SLAB - 0.1, 50), (12, POST), (GROUP - 0.4, POST), (GROUP, POST - 0.8)]
    )
    # One vent foot supports either stock width. The optional version retains
    # parallel slot walls to the sole over the entire height of the pedestal.
    tracks = rail_body(
        3.0 if width is None else width, GROUP - SLAB + 0.1, SLAB - 0.1, vent_stop=True
    )
    body = sole.union(tower).union(tracks)
    if width is not None:
        body = body.cut(gap_cut(width, GROUP, SLAB))
    return body.cut(socket(GROUP, False)).cut(guide(GROUP - PIN_Z))


def plate():
    # Original 15.4 mm rim channel and 30 mm straight arms in tote coordinates.
    low = -11.4
    high = 90.5
    diagonal = 118.0 - high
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
    deck = relieved_solid(outline, SLAB, bevel=0.5)
    arms = []
    profile = [
        (-9.2, SLAB - 0.25),
        (0, SLAB - 0.25),
        (0, SLAB + 13),
        (-2, SLAB + 15),
        (-5.5, SLAB + 15),
        (-6, SLAB + 14.5),
        (-6, SLAB + 11),
    ]
    for points in (profile, [(15.4 - x, z) for x, z in profile]):
        arm = (
            cq.Workplane("XZ")
            .polyline(points)
            .close()
            .extrude(30)
            .translate((0, 90, 0))
        )
        arm = arm.faces(">Y or <Y").edges().chamfer(0.35)
        arms.append(arm)
    guides = arms[0].union(arms[1])
    deck = deck.union(guides).union(
        guides.rotate((0, 0, 0), (0, 0, 1), 90).mirror("YZ")
    )
    deck = deck.translate((-CENTER, -CENTER, 0))
    boss = octloft(
        [
            (0, POST),
            (12.6, POST),
            (18.6, POST - 12),
            (GROUP - 0.4, POST - 12),
            (GROUP, POST - 12.8),
        ]
    )
    s = deck.union(boss).cut(guide(PIN_Z)).cut(socket(0, True))
    # A shoulder centers the protruding key. The through opening eliminates the
    # roof above a blind pocket when the plate is printed right side up.
    s = s.cut(
        key_loft(
            [
                (HALF + 0.15, KEY),
                (HALF + 0.20, KEY),
                (HALF + 1.30, KEY - 2.2),
                (GROUP + 0.1, KEY - 2.2),
            ]
        )
    )
    # Clear the panel top across either stock thickness up to the original rim seat.
    return s.cut(gap_cut(3.15, SLAB + 0.05, -0.025))


def gauge(nominal):
    # Three equal-depth groove specimens. The marked end has one notch at
    # nominal, then two / three notches at the successively wider entrances.
    block = (
        cq.Workplane("XY")
        .box(34, 12, 8, centered=(True, False, False))
        .edges()
        .chamfer(0.45)
    )
    for i, extra in enumerate((0, 0.15, 0.25)):
        x = -11 + 11 * i
        w = nominal + extra
        profile = [
            (x - w / 2 + 0.40, 8.2),
            (x + w / 2 - 0.40, 8.2),
            (x + w / 2, 8.6),
            (x + w / 2, 13),
            (x - w / 2, 13),
            (x - w / 2, 8.6),
        ]
        block = block.cut(prism(profile, 9))
        for j in range(i + 1):
            m = x + (j - i / 2) * 2
            block = block.cut(prism([(m - 0.65, -0.1), (m + 0.65, -0.1), (m, 1)], 9))
    return block
