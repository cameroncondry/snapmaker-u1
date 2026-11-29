"""Generate the supported print orientations and assembled STEP."""

import json
import shutil
import cadquery as cq
from design import OUT, Fit, assembled, print_parts, r8, BASE_Z, C

WORK = OUT.parents[2] / ".tmp/r09"
PLATE = OUT.parent / "revision-06"


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    for ext in ("3mf", "stl"):
        name = "01-corner-fit-saddle." + ext
        shutil.copyfile(PLATE / name, OUT / name)
    assembly = assembled(Fit())
    parts = print_parts(assembly)
    r8.prior.OUT = OUT
    results = {}
    for name, part in parts.items():
        results[name] = r8.prior.export(name, part, (270, 270, 270))
        if name[:2] in ("01", "02", "03", "04"):
            cq.exporters.export(part, str(WORK / (name + ".step")))
    # Drop-in Mini orientation; the slicer places the pre-rotated object on the bed.
    diagonal = parts["01-post-side"].rotate((0, 0, 0), (0, 0, 1), 45)
    results["01B-post-mini-diagonal"] = r8.prior.export(
        "01B-post-mini-diagonal", diagonal, (180, 180, 180)
    )
    assy = cq.Assembly(name="Tote Topper 210 revision 09")
    for name, part in assembly.items():
        assy.add(part, name=name)
    assy.export(str(OUT / "tote-topper-210-assembly.step"))
    (OUT / "meshes.json").write_text(json.dumps(results, indent=2) + "\n")
    green, brass, clay = (0.25, 0.38, 0.31), (0.91, 0.73, 0.38), (0.89, 0.41, 0.19)
    colors = dict(base=green, post=green, pin=brass, locator=brass, plate=clay)

    def face_camera(part):
        return part.rotate((C, C, 0), (C, C, 1), -90)

    r8.render_scene(
        [(face_camera(p), colors[n]) for n, p in assembly.items()],
        OUT / "assembly.png",
        focus=(C, C, 110),
        scale=3.15,
    )
    short = assembly["post"].intersect(r8.box(55, 55, 32, BASE_Z))
    exploded = [
        (assembly["base"], green),
        (short.translate((0, 0, 32)), green),
        (assembly["pin"].translate((25, 25, 32)), brass),
    ]
    r8.render_scene(
        [(face_camera(p), c) for p, c in exploded],
        OUT / "base-joint.png",
        focus=(C, C, 42),
        scale=5.0,
    )


if __name__ == "__main__":
    main()
