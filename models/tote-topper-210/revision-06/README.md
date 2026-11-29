# Tote Topper 210 - Revision 06

Revision 06 pairs the [revision 05 plate](../revision-05/README.md) with a tighter 24.30 mm key. The user reported the revision 05 plate grips the inverted tote rim without visible flex. The 15.4 mm rim channels, 12 mm guide height, plate outline and socket retain that geometry.

## Print order

1. Mini: print the two planned plates using the successful profile. The [plate 3MF](01-corner-fit-saddle.3mf) has revision 05 geometry.
2. U1: print one [post-key test](02-post-key-fit-test.3mf) using the PETG profile planned for the legs. It is the top 10 mm of the full leg, with 5 mm of post below the 5 mm key. It measures 32 x 32 x 10 mm. Place the flat cut face on the bed, with the key up. Supports are off for the diagnostic slice.
3. Seat the key by hand and check side play, rocking and release. Try locating and seating it with limited visibility to simulate reaching the rear of the tote. If it binds, identify whether the interference is at the mouth, a flat, or a diagonal before changing dimensions.
4. If it fits, print one [full U1 leg](03-leg-U1-print-four.3mf) upright, then check the actual stance and shoulder fit before printing the remaining three. It already has the test's key and shoulder. The file contains one 110 x 110 x 210 mm leg.
5. Test all four supports with the empty tote on an empty table. Check ventilated clearance over the Mini through full bed and toolhead travel.

The 24.30 mm key fits the existing 24.50 mm socket with 0.10 mm nominal normal clearance on all eight faces. The 0.5 mm key lead-in and the tapered edge of the post shoulder are retained. Printed clearance depends on extrusion and the two printers. Revision 06 key fit and full assembly stability are pending physical testing.

## Stability and assembly limits

The 32 mm post, 110 mm foot and 210 mm rim seat are unchanged. Saddles sit on the 205 mm shoulder and lift off vertically; they are not latched. Lift the tote itself, not the legs or saddles.

Four independent legs are not a braced frame. Before putting the tote over the printer, test all four supports with the empty tote on an empty table. If feet walk or tip under a gentle lateral nudge, revise the support arrangement before use. Cardboard may block drafts but is not assumed to brace the assembly. Keep the full bed travel, cable/PTFE loop, startup/end moves and full print height clear, with cooling vents and controls accessible. Do not put stored items in the elevated tote.

## Digital verification

Run `python build_model.py` and `python check_geometry.py` in this directory with the pinned Python 3.12 dependencies in `requirements.txt`. The build derives the tester directly from the full leg, exports STL and geometry-only 3MF files, and creates an assembly STEP and geometry previews. Tests check the archive baseline, the insertion path, the measured clearance, the test footprint, and the overlap between the leg and plate. See [validation](validation.json) and [check results](QA.txt).
