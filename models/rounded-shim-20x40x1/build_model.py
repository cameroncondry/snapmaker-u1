"""Build a constant-thickness shim. All dimensions are millimetres."""
from pathlib import Path
import json
import math
import cadquery as cq
import numpy as np
import trimesh

OUT = Path(__file__).resolve().parent
WIDTH = 20.0
LENGTH = 40.0
THICKNESS = 1.0
REAR_RADIUS = 2.0
NAME = 'shim_20x40x1'


def build():
    w, l, r = WIDTH, LENGTH, REAR_RADIUS
    assert l > w / 2 + r and 0 < r <= w / 2 and THICKNESS > 0
    # Start on the rear edge. Nose is a tangent semicircle, radius WIDTH/2.
    k = math.sqrt(0.5)
    outline = (cq.Workplane('XY').moveTo(r, 0).lineTo(w-r, 0)
        .threePointArc((w-r+r*k, r-r*k), (w, r))
        .lineTo(w, l-w/2)
        .threePointArc((w/2, l), (0, l-w/2))
        .lineTo(0, r)
        .threePointArc((r-r*k, r-r*k), (r, 0)).close())
    return outline.extrude(THICKNESS)


if __name__ == '__main__':
    shim = build()
    assert shim.val().isValid() and shim.solids().size() == 1
    cq.exporters.export(shim, str(OUT / (NAME+'.stl')), tolerance=0.005, angularTolerance=0.05)
    cq.exporters.export(shim, str(OUT / (NAME+'.step')))
    mesh = trimesh.load_mesh(OUT / (NAME+'.stl'))
    assert mesh.is_watertight and mesh.is_winding_consistent
    assert len(mesh.split()) == 1 and mesh.volume > 0
    assert np.allclose(mesh.extents, [WIDTH, LENGTH, THICKNESS], atol=0.005)
    assert np.allclose(mesh.bounds[0], [0, 0, 0], atol=0.005)
    imported = cq.importers.importStep(str(OUT / (NAME+'.step')))
    assert imported.val().isValid() and imported.solids().size() == 1
    report = dict(overall_mm=[WIDTH, LENGTH, THICKNESS],
        stl_extents_mm=mesh.extents.tolist(), nose_radius_mm=WIDTH/2,
        rear_corner_radius_mm=REAR_RADIUS, constant_thickness=True,
        cad_valid=True, stl_watertight=True, single_connected_body=True,
        step_reimport_valid=True, physical_fit_tested=False,
        sliced=False, volume_mm3=shim.val().Volume())
    (OUT / 'validation.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))
