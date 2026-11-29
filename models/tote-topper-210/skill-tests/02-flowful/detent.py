"""One-sided, reversible detent pin. XY flex keeps the beams in-plane."""

import cadquery as cq


def pin():
    # Far post wall is at pin-local x=27.58 mm. A generous ramp on each
    # side of the bump allows installation and removal using the handle.
    outline = [
        (-26.8, -3.3),
        (-26.1, -4),
        (-23.4, -4),
        (-22.7, -3.3),
        (-22.7, -2),
        (27.65, -2),
        (29.8, -2.58),
        (31.8, -2),
        (32.6, -1.35),
        (32.6, 1.35),
        (31.8, 2),
        (29.8, 2.58),
        (27.65, 2),
        (-22.7, 2),
        (-22.7, 3.3),
        (-23.4, 4),
        (-26.1, 4),
        (-26.8, 3.3),
    ]
    body = cq.Workplane("XY").polyline(outline).close().extrude(4)
    # Round slot root reduces notch sensitivity. The 1.4 mm beam webs are
    # rectangular and lie flat on the bed for continuous perimeter paths.
    slit = cq.Workplane("XY").center(26, 0).rect(16, 1.2).extrude(4)
    relief = cq.Workplane("XY").center(18, 0).circle(0.75).extrude(4)
    return body.edges("#Z").chamfer(0.15).cut(slit.union(relief))
