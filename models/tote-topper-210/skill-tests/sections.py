"""Render measured sections of the generated solids for the comparison sheet."""

import cadquery as cq
import numpy as np
import trimesh
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from common import HERE, WORK, r8


def section(ax, part, normal, origin, axes, color, style="-"):
    vertices, faces = part.val().tessellate(0.035)
    mesh = trimesh.Trimesh([v.toTuple() for v in vertices], faces, process=False)
    lines = trimesh.intersections.mesh_plane(mesh, normal, origin)
    ax.add_collection(
        LineCollection(
            lines[:, :, axes], colors=color, linewidths=1.7, linestyles=style
        )
    )
    ax.autoscale()
    ax.set_aspect("equal")
    ax.tick_params(labelsize=7)
    ax.spines[["top", "right"]].set_visible(False)


if __name__ == "__main__":
    from build import pin

    copper = "#ba6336"
    green = "#135957"
    gray = "#737b83"
    fig, panels = plt.subplots(
        3, 1, figsize=(8.2, 7.0), layout="constrained", height_ratios=[1.1, 0.85, 1.3]
    )
    for ax, title in zip(
        panels,
        [
            "1   Tapered foot  |  centre section",
            "2   Reversible detent pin  |  section halfway through its thickness",
            "3   Deeper guide  |  base and lower post section",
        ],
    ):
        ax.set_title(title, loc="left", fontsize=12, weight="bold")
        ax.set_xlabel("mm", loc="right", fontsize=8)
    plane = (0, 1, 0)
    origin = (27, 27, 0)
    section(panels[0], r8.foot(), plane, origin, [0, 2], gray, "--")
    section(
        panels[0],
        cq.importers.importStep(str(WORK / "trilly-foot.step")),
        plane,
        origin,
        [0, 2],
        green,
    )
    panels[0].set_ylim(-1, 15)
    panels[0].text(-26, 10, "Dashed = revision 08", color=gray, fontsize=9)
    section(panels[1], pin(), (0, 0, 1), (0, 0, 2), [0, 1], green)
    panels[1].set_ylim(-7, 7)
    panels[1].text(14, -6.2, "Split spring tip", color=green, fontsize=9)
    for name, color in [("base", copper), ("post", green)]:
        p = cq.importers.importStep(str(WORK / ("khana-" + name + ".step")))
        section(panels[2], p, plane, origin, [0, 2], color)
    panels[2].set_xlim(-2, 66)
    panels[2].set_ylim(18, 56)
    panels[2].hlines(40, 15, 39, color=gray, linestyle="--")
    panels[2].text(40, 41, "Former peg tip", color=gray, fontsize=9)
    panels[2].text(-1, 52, "Post", color=green, fontsize=9)
    panels[2].text(52, 20, "Base", color=copper, fontsize=9)
    fig.savefig(HERE / "sections.png", dpi=150)
