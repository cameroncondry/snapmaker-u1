# Tote Topper 210 · Revision 10

**Print the [paired locator test](mini-locator-fit-pair.3mf) on the A1 Mini in PETG HF.** With the plate viewed from the front, the left locator tests 0.05 mm and the right tests 0.00 mm per face. Open as geometry in the same calibrated 0.2 mm profile as the reference print. Both locators print upright, with the long post end on the bed. Keep the pair grouped, preserve its rotation, and mark the parts L and R before lifting them off the bed.

The 0.10 mm reference released when the edge of the plate was pushed. Only the short end that enters the printed plate changes. All four straight flats and four diagonal flats move by the same distance along their face normals. Both ends retain their 0.45 mm lead-ins.

| Version | Short plate end, across flats | Gap per face in 24.50 mm plate socket | Long post end |
|---|---:|---:|---:|
| Printed reference | 24.30 mm | 0.10 mm | 24.30 mm |
| [Production locator · left](04-plate-locator-0p05.3mf) | 24.40 mm | 0.05 mm | 24.30 mm |
| [Comparison locator · right](test-plate-locator-0p00.3mf) | 24.50 mm | 0.00 mm nominal | 24.30 mm |

1. Let both parts cool. Put the 15 mm end of the **left** locator in the post or [existing upper post coupon](../revision-09/07-upper-post-coupon.3mf). The 4.5 mm end faces the plate.
2. Seat the plate with finger pressure and repeat the same edge push. Watch which joint moves. If the locator comes out attached to the plate, the movement is at the post end.
3. Repeat with the **right** locator. Its nominal line-to-line fit can bind after printing. Stop if it needs force or flexes the plate.
4. Keep the loosest candidate that stays seated under that push and still releases deliberately. The left one is already the provisional production part.
5. Try one complete corner before printing a batch. Reuse your printed plate and the [revision 09 foot, post and pin](../revision-09/README.md). The [current assembled STEP](tote-topper-210-assembly.step) contains the 0.05 mm locator.

## Rebuild and verification

Run [build.py](build.py) with Python 3.12 and the [pinned CAD dependencies](../revision-08/requirements.txt). Its production fit inherits revision 09 and overrides only the plate clearance. It checks insertion and contact against the actual plate on all eight faces, probes the unchanged post interface, compares the paired 3MF meshes to the individual STLs and reimports the assembly STEP. The [mesh measurements](measurements.json) and [Mini dry slice](mini-slice.json) record CAD dimensions and slicer predictions. Retention under an edge push needs the physical test.
