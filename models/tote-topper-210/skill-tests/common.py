"""Shared coordinate system and unmodified revision 08 component factories."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASELINE = HERE.parent / "revision-08"
WORK = HERE.parents[2] / ".tmp/skill-trials"
sys.path.insert(0, str(BASELINE))
import build_model as r8


def prepare():
    import cadquery as cq

    originals = r8.assembly_parts()
    originals["peg"] = r8.base_peg()
    for name, solid in originals.items():
        cq.exporters.export(solid, str(WORK / (name + ".step")))


if __name__ == "__main__":
    prepare()
