# Tote Topper 210 · Revision 10

**[Open the full production set](production/README.md).** Start with the common Mini or U1 leg, common foot, existing plate, and the 0.00 mm reversible top key, separate bottom key and two pins. A 0.10 mm kit fits the same housings.

## Earlier banded fit tests

The archived [paired locator test](mini-locator-fit-pair.3mf) used 0.05 mm on the left and 0.00 mm on the right per plate face. Both long post ends measured 24.30 mm in CAD. The following instructions and links document the trial geometry.

The 0.10 mm reference released when the edge of the plate was pushed. Only the short end that enters the printed plate changes. All four straight flats and four diagonal flats move by the same distance along their face normals. Both ends retain their 0.45 mm lead-ins.

| Version | Short plate end, across flats | Gap per face in 24.50 mm plate socket | Long post end |
|---|---:|---:|---:|
| Printed reference | 24.30 mm | 0.10 mm | 24.30 mm |
| [Earlier provisional locator · left](04-plate-locator-0p05.3mf) | 24.40 mm | 0.05 mm | 24.30 mm |
| [Comparison locator · right](test-plate-locator-0p00.3mf) | 24.50 mm | 0.00 mm nominal | 24.30 mm |

1. Let both parts cool. Put the 15 mm end of the **left** locator in the post or [existing upper post coupon](../revision-09/07-upper-post-coupon.3mf). The 4.5 mm end faces the plate.
2. Seat the plate with finger pressure and repeat the same edge push. Watch which joint moves. If the locator comes out attached to the plate, the movement is at the post end.
3. Repeat with the **right** locator. Its nominal line-to-line fit can bind after printing. Stop if it needs force or flexes the plate.
4. Record which joint moves under the edge push, which end was measured, and both widths across the straight flats.
5. The [trial STEP](tote-topper-210-assembly.step) contains the earlier 0.05 mm locator and integral-peg foot. Use the [production assembly](production/fit-0p00/tote-topper-0p00.step) for the removable bottom key.

## Rebuild and verification

Run [build.py](build.py) with Python 3.12 and the [pinned CAD dependencies](../revision-08/requirements.txt). Its production fit inherits revision 09 and overrides only the plate clearance. It checks insertion and contact against the actual plate on all eight faces, probes the unchanged post interface, compares the paired 3MF meshes to the individual STLs and reimports the assembly STEP. The [mesh measurements](measurements.json) and [Mini dry slice](mini-slice.json) record CAD dimensions and slicer predictions. Retention under an edge push needs the physical test.
