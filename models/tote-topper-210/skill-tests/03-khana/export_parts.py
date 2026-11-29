"""Transfer the two redesigned B-reps to the shared packaging environment."""

from build123d import export_step
from assembly import WORK, solids

if __name__ == "__main__":
    for name, part in solids().items():
        if name in ("base", "post"):
            export_step(part, WORK / ("khana-" + name + ".step"))
