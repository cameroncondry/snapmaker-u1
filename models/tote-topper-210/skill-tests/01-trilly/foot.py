"""Build123d single-part optimization with all original mating faces protected."""

from pathlib import Path
from build123d import (
    Axis,
    chamfer,
    Plane,
    Polygon,
    Pos,
    Rot,
    extrude,
    import_step,
    export_step,
)

WORK = Path(__file__).resolve().parents[4] / ".tmp/skill-trials"


def tapered_foot():
    original = import_step(WORK / "base.step")
    # Four planar cuts remove stock only outside the 64 mm pedestal root.
    # The 110 mm sole retains the original bottom edge break.
    wedge = Plane.XZ * Polygon(
        (32, 7), (35.4, 3.6), (57, 3.6), (57, 10), (32, 10), align=None
    )
    tool = extrude(wedge, amount=65, both=True)
    foot = original
    for angle in (0, 90, 180, 270):
        foot = foot - Pos(27, 27, 0) * Rot(0, 0, angle) * tool
    rim_edges = foot.edges().filter_by_position(Axis.Z, 3.599, 3.601)
    return chamfer(rim_edges, 0.45)


if __name__ == "__main__":
    export_step(tapered_foot(), WORK / "trilly-foot.step")
