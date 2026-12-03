"""Tote Topper V2. Local receiver axis is at (0,0); tabletop Z is zero."""

from math import dist, sqrt
import cadquery as cq

SLAB = 3.6
GROUP = 25.2
RIM_WIDTH = 16.0
RIM_GUIDE = 15.0
PLATE_HEIGHT = SLAB + RIM_GUIDE
HALF = GROUP / 2
PIN_Z = 7.2
GROOVE_DEPTH = 3.4
POST = 34.8
KEY = 16.0
LENGTH = 232.0
SEAT = GROUP + LENGTH + SLAB
CENTER = 35.0
PANEL = -3.5
PANELS = {"board-2p75": (2.75, 2.75), "board-1p75": (1.75, 1.70)}
FITS = {"snug": 0.10, "loose": 0.20}
TRIAL_PINS = {
    "pin-trial-000": 0.00,
    "pin-interference-005": -0.05,
    "pin-interference-010": -0.10,
}
WIDTH_TRIALS = {
    "pin-width-perfect-000": 0.00,
    "pin-width-snug-010": 0.10,
    "pin-width-loose-020": 0.20,
}
# Total width clearance, multiplier on the shoulder-to-peak rise, head dots.
DETENT_TRIALS = {
    "pin-test-1-interference-010": (-0.10, 1.0, 1),
    "pin-test-2-interference-020": (-0.20, 1.0, 2),
    "pin-test-3-snug-bump-150": (0.10, 1.5, 3),
    "pin-test-4-snug-bump-200": (0.10, 2.0, 4),
}
# Relaxed full widths at the shaft and peak, followed by flush-head lines.
PIN_FITS = {
    "perfect": (4.90, 5.76, 1),
    "snug": (4.70, 5.76, 2),
    "loose": (4.60, 5.56, 3),
}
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


def bore(stations, z, vertical=False, key_port=False):
    # Vertical side flats define detent width. Sloping roofs print upright.
    rings = []
    for x, w, r in stations:
        a = w / 2
        floor = -1.96 if key_port else -2.02
        # The leg prints with this bore along build Z. Its square guide can
        # therefore have two flat lands and work identically at either end.
        if vertical:
            shape = [(-a, floor), (a, floor), (a, -floor), (-a, -floor)]
        elif key_port:
            # Short flat crown preserves the end wall of the upright key.
            # The narrowing shoulders are 45 degrees; only the crown bridges.
            crown = 3.05
            half_bridge = r - crown
            shape = [
                (-a, floor),
                (a, floor),
                (a, r - a),
                (half_bridge, crown),
                (-half_bridge, crown),
                (-a, r - a),
            ]
        else:
            shape = [(-a, floor), (a, floor), (a, r - a), (0, r), (-a, r - a)]
        rings.append(
            cq.Workplane("YZ").workplane(offset=x).polyline(shape).close().val()
        )
    return frame(cq.Workplane(obj=cq.Solid.makeLoft(rings, ruled=True)), z)


def frame(part, z):
    return part.rotate((0, 0, 0), (0, 0, 1), 225).translate((0, 0, z))


def guide(z, vertical=False):
    # Fixed pass-through accommodates the largest relaxed centre detent.
    h = POST / 2
    return bore(
        [
            (-h - 2, 6.95, 5.12),
            (-h, 6.95, 5.12),
            (-h + 0.35, 6.70, 5.06),
            (-h + 1.65, 6.70, 5.06),
            (-h + 1.65 + 0.01, 5.65, 4.34),
            (h - 0.35, 5.65, 4.34),
            (h, 6.00, 4.69),
            (h + 2, 6.00, 4.69),
        ],
        z,
        vertical,
    )


def key(gap):
    width = KEY - 2 * gap
    k = key_loft(
        [(0, width - 1.8), (0.9, width), (GROUP - 0.9, width), (GROUP, width - 1.8)]
    )
    for z in (HALF - PIN_Z, HALF + PIN_Z):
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
                key_port=True,
            )
        )
    return k


def pin(gap, slit_width=1.14):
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
    body = fork(side, slit_width, 1.30)
    if slit_width == 0.95:  # Retained as the original, unmarked comparison pin.
        return body
    return mark_head(body, {0.10: 2, 0.20: 3}[gap], dots=False)


def trial_pin(gap):
    return mark_head(detent_pin(gap, 0.20), 1 + round(-gap / 0.05), dots=True)


def detent_pin(gap, bump_rise):
    # Clearance is measured on the short lands inside the key pocket.
    # The shank passing through the seated throat has 0.08 mm relief per face.
    land = 2.40 - gap
    side = [
        (-17.4, 2.88),
        (-17.12, 3.12),
        (-15.90, 3.12),
        (-15.90, 2.32),
        (-3.15, 2.32),
        (-2.05, land),
        (-1.15, land),
        (-0.65, land + bump_rise),
        (0.45, land + bump_rise),
        (1.85, land),
        (2.05, land),
        (3.15, 2.32),
        (9.5, 2.32),
        (12, 2.38),
        (16.65, 2.38),
        (17.15, 2.34),
    ]
    return fork(side, 0.85, 1.66)


def width_trial_pin(total_gap, bump_scale=1.0, dots=0):
    # Half widths of the unchanged key at mid-height. Clearance is diametral.
    shank = (4.80 - total_gap) / 2
    standard_peak = (5.56 - total_gap) / 2
    # A 0.44 mm width step is 0.02 mm more pronounced than the previous stop.
    land = standard_peak - 0.44 / 2
    peak = land + 0.22 * bump_scale
    side = [
        (-17.4, 2.88),
        (-17.12, 3.12),
        (-15.90, 3.12),
        (-15.90, shank),
        (-3.15, shank),
        (-2.05, land),
        (-0.30, land),
        (0.40, peak),
        (1.15, peak),
        (2.05, land),
        (2.20, land),
        (3.15, shank),
        (16.65, shank),
        (17.15, shank - 0.05),
    ]
    # A longer spring reaches the throat width while keeping both tips on the pusher.
    body = fork(side, 0.85, 1.66, root=-14.8)
    if dots:
        body = flex_relief(body, peak)
    return mark_head(
        body, dots or 1 + round(total_gap * 10), dots=bool(dots), depth=0.42
    )


def production_pin(label):
    shaft, bump, marks = PIN_FITS[label]
    a, peak = shaft / 2, bump / 2
    # Two uninterrupted ramps replace the recessed shoulders on the dotted trials.
    side = [
        (-17.40, 2.88),
        (-17.12, 3.12),
        (-15.90, 3.12),
        (-15.90, a),
        (-3.15, a),
        (0.40, peak),
        (1.15, peak),
        (3.15, a),
        (16.65, a),
        (17.15, a - 0.05),
    ]
    body = flex_relief(fork(side, 0.85, 1.66, root=-14.8), peak)
    return mark_head(body, marks, dots=False, depth=0.54, floor_width=0.44)


def flex_relief(body, peak):
    # Leave 0.06 mm between the inner faces when the peak passes the throat.
    # Widen only the local slit where the tested fork would bottom out.
    extra = max(0.0, 2 * peak - 4.80 + 0.06 - 0.91)
    if extra:

        def inner(x):
            return (0.85 + (1.66 - 0.85) * max(0, x + 1) / 18.6) / 2

        lip = [
            (x, inner(x) + offset)
            for x, offset in [
                (-3.15, 0),
                (-0.30, extra / 2),
                (2.20, extra / 2),
                (4.0, 0),
            ]
        ]
        body = body.cut(prism(lip + [(x, -y) for x, y in reversed(lip)], SLAB))
    return body


def mark_head(pin, count, dots, depth=0.32, floor_width=None):
    # The exposed end is the -X face at x=-17.40. The bed face is Z=0.
    # Use a square on the four-dot head to keep the dots inside the bevel.
    centers = [(1.50 * (i - (count - 1) / 2), SLAB / 2) for i in range(count)]
    if dots and count == 4:
        centers = [(y, SLAB / 2 + dz) for y in (-0.80, 0.80) for dz in (-0.70, 0.70)]
    for y, z in centers:
        wires = []
        for x, inset in ((-17.41, 0), (-17.40 + depth, depth + 0.01)):
            face = cq.Workplane("YZ").workplane(offset=x).center(y, z)
            if dots:
                outline = face.circle(0.58 - inset)
            else:
                width = 0.96 - 2 * inset
                if floor_width is not None:
                    # Keep the existing 0.94 mm opening; blunt the floor so the
                    # extra depth is visible to both 0.22 and 0.42 mm outlines.
                    fraction = (x + 17.40) / depth
                    width = 0.94 + fraction * (floor_width - 0.94)
                outline = face.slot2D(2.08 - 2 * inset, width, angle=90)
            wires.append(outline.val())
        pin = pin.cut(cq.Solid.makeLoft(wires, ruled=True))
    return pin


def fork(side, slit_width, tip_width, root=-13.6):
    p = relieved_solid(side + [(x, -y) for x, y in reversed(side)], SLAB, bevel=0.23)
    half_slit = slit_width / 2
    slit = prism(
        [
            (root, -half_slit),
            (-1, -half_slit),
            (17.6, -tip_width / 2),
            (18, -tip_width / 2),
            (18, tip_width / 2),
            (17.6, tip_width / 2),
            (-1, half_slit),
            (root, half_slit),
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


def leg(width):
    h = LENGTH
    shell = octloft(
        [(0, POST - 0.7), (0.35, POST), (h - 0.35, POST), (h, POST - 0.7)]
    ).cut(gap_cut(width, h, 0))
    shell = shell.cut(socket(0, True, True)).cut(guide(PIN_Z, True))
    shell = shell.cut(socket(h, False, True)).cut(guide(h - PIN_Z, True))
    return shell


def side_print(s):
    s = s.rotate((0, 0, 0), (0, 0, 1), -45).rotate((0, 0, 0), (0, 1, 0), -90)
    return s.translate((0, 0, -s.val().BoundingBox().zmin))


def groove_profile(width):
    """Section in depth/lateral coordinates, with the mouth at depth zero."""
    a = width / 2
    floor = -GROOVE_DEPTH
    return [
        (floor, -a + 0.45),
        (floor + 0.45, -a),
        (-0.35, -a),
        (0, -a - 0.35),
        (80, -a - 0.35),
        (80, a + 0.35),
        (0, a + 0.35),
        (-0.35, a),
        (floor + 0.45, a),
        (floor, a - 0.45),
    ]


def gap_cut(width, height, z):
    p = [
        (POST / 2 + depth, PANEL + lateral) for depth, lateral in groove_profile(width)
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
    body = sole.union(tower)
    if width is not None:
        body = body.cut(gap_cut(width, GROUP, SLAB))
    return body.cut(socket(GROUP, False)).cut(guide(GROUP - PIN_Z))


def plate():
    # Keep the datum-side wall and shift the opposite wall and deck facet together.
    toe = -10.9
    low = toe - 0.5
    high = 90.5
    diagonal = 90 + RIM_WIDTH - toe + sqrt(2) * 0.5 - high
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
        (toe - 0.125, SLAB - 0.25),
        (0, SLAB - 0.25),
        (0, SLAB + 13),
        (-2, SLAB + 15),
        (-5.5, SLAB + 15),
        (-6, SLAB + 14.5),
        (-6, SLAB + 12),
        (toe + 4.8, SLAB + 9.6),
    ]
    for points in (profile, [(RIM_WIDTH - x, z) for x, z in profile]):
        arm = (
            cq.Workplane("XZ")
            .polyline(points)
            .close()
            .extrude(30)
            .translate((0, 90, 0))
        )
        ends = [
            e
            for e in arm.edges().vals()
            if e.BoundingBox().ylen < 1e-6
            and e.BoundingBox().zlen > 6
            and e.BoundingBox().xlen > 2
        ]
        arm = arm.newObject(ends).chamfer(0.5)
        ends = [
            e
            for e in arm.edges().vals()
            if abs(e.Center().z - SLAB - 15) < 1e-6 and e.BoundingBox().ylen < 1e-6
        ]
        arm = arm.newObject(ends).chamfer(0.4)
        arms.append(arm)
    guides = arms[0].union(arms[1])
    for y, direction in ((60, 1), (90, -1)):
        for x, outward in ((0, -1), (RIM_WIDTH, 1)):
            guides = guides.cut(
                prism([(x, y), (x + outward, y), (x, y + 2 * direction)], 16, SLAB)
            )
    footprint = (
        cq.Workplane("XY")
        .add(deck.faces(">Z").val().outerWire().translate((0, 0, -1)))
        .toPending()
        .extrude(30)
    )
    guides = guides.intersect(footprint)
    deck = deck.union(guides).union(
        guides.rotate((0, 0, 0), (0, 0, 1), 90).mirror("YZ")
    )
    deck = deck.translate((-CENTER, -CENTER, 0))
    # Leave both diagonal pin-bearing cheeks at full span. Trim the four
    # side faces to reduce bulk, then taper once directly to the stack plane.
    boss = octloft([(0, POST), (14.05, POST), (PLATE_HEIGHT, POST - 10.4)])
    trim = relieved_solid(
        [(-16.45, -16.45), (16.45, -16.45), (16.45, 16.45), (-16.45, 16.45)],
        PLATE_HEIGHT,
        bevel=0.35,
    )
    boss = boss.intersect(trim)
    # Follow the key's 0.9 mm end bevel with clearance up to its flat end.
    lower_bore = key_loft(
        [
            (-0.1, KEY + 1),
            (0, KEY + 1),
            (0.5, KEY),
            (HALF - 0.9, KEY),
            (HALF, KEY - 1.8),
        ]
    )
    # Clip each corner of the upper opening. The resulting eight small seats
    # bridge between adjacent socket walls and leave the center open.
    ring = key_wire(KEY - 1.8)
    opening = []
    for i, corner in enumerate(ring):
        for adjacent in (ring[i - 1], ring[(i + 1) % len(ring)]):
            fraction = 2.0 / dist(corner, adjacent)
            opening.append(
                tuple(a + (b - a) * fraction for a, b in zip(corner, adjacent))
            )
    upper_bore = prism(opening, PLATE_HEIGHT - HALF + 0.1, HALF)
    return deck.union(boss).cut(guide(PIN_Z)).cut(lower_bore.union(upper_bore))


def gauge():
    """Two labeled working throats with the same floor and entry as the post."""
    body = (
        cq.Workplane("XY")
        .box(25, 10, 5, centered=(True, True, False))
        .edges()
        .chamfer(0.35)
    )
    for x, (_, width) in zip((-6, 6), PANELS.values()):
        section = [(x + offset, 5 + depth) for depth, offset in groove_profile(width)]
        body = body.cut(prism(section, 5))
        label = (
            cq.Workplane("XY")
            .text(f"{width:.2f}", 3.5, 0.5, font="Arial", kind="bold")
            .translate((x, -2, 4.65))
        )
        body = body.cut(label)
    return body
