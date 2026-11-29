"""Draw the installed joint from mid-plane sections of the actual CAD solids."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from design import OUT, C, PIN_Z, Fit, assembled, cq


def profile(ax, part, color):
    local = (
        part.translate((-C, -C, -PIN_Z))
        .rotate((0, 0, 0), (0, 0, 1), -225)
        .rotate((0, 0, 0), (1, 0, 0), -45)
    )
    # The section is normal to the flat printable pin. Wiring preserves holes.
    face = cq.Workplane("XY").add(local.val()).section()
    for item in face.faces().vals():
        pts = []
        codes = []
        for wire in item.Wires():
            edges = wire.sample(0.025)[0]
            xy = [(v.x, v.y) for v in edges]
            if not xy:
                continue
            pts += xy + [xy[0]]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(xy) - 1) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(pts, codes), fc=color, ec="#23332e", lw=0.7))


def main():
    parts = assembled(Fit())
    fig, ax = plt.subplots(figsize=(10, 3.9))
    for name, color in (("post", "#9eb6a6"), ("base", "#d2ab7b"), ("pin", "#efce6a")):
        profile(ax, parts[name], color)
    ax.set(xlim=(-28, 28), ylim=(-10, 10), aspect="equal")
    for text, point, label in (
        ("Blade recess", (-18.6, 4.9), (-24, 8.5)),
        ("Round flexure root", (-7, 0.15), (-6, -8.3)),
        ("Relieved barb pocket", (12.5, 3.1), (16, 8.5)),
    ):
        ax.annotate(
            text,
            xy=point,
            xytext=label,
            ha="center",
            fontsize=10,
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.94),
            arrowprops=dict(arrowstyle="-", color="#243530", lw=1),
        )
    ax.set_axis_off()
    ax.set_title(
        "Installed pin · section through both fingers",
        loc="left",
        weight="bold",
        fontsize=14,
    )
    fig.text(
        0.13,
        0.11,
        "Green  post       Tan  foot peg       Yellow  removable PETG pin",
        fontsize=10,
    )
    fig.savefig(OUT / "pin-section.png", dpi=150, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


if __name__ == "__main__":
    main()
