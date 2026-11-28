# Tote Topper 210 - Revision 05

Current prototype for a ventilated draft shield using an inverted Sterilite 2248 58 qt tote. The rim seating height remains 210 mm. No panels or mounting features are included.

## What changed

The plate boundary and guide footprint now share the same derived geometry. The outer buttress toe meets the start of the plate's 0.5 mm chamfer at the seating plane. The opposite toe meets the inset of the large 45-degree plate edge. This removes the unused shelf and extra corner facet without changing the fitted channel or post interface.

The main diagonal moves inward; the outer bounds become 101.8913 mm square. The guide ends remain at 90 mm and the plate extends to 90.5 mm there to retain its edge break. Central guide roots, socket neighborhood and rim seating strips are compared against revision 04 by solid subtraction. Measured saddle solid volume falls by 3.21%, from 51,150.19 to 49,508.98 cubic mm. See `comparison.json` for exact values. This is a geometry comparison, not a strength rating.

The compact coupon, post-key test and leg are unchanged from revision 04. Revisions 01-04 remain preserved. All corner treatments remain flat chamfers; no keyholes or diagnostic shims are added.

## Files and next tests

1. `01-corner-fit-saddle.3mf` (or STL): print one plate on the Mini, flat bottom down and channels up. Overall size 101.8913 x 101.8913 x 17 mm. Try both channels on all four corners of the inverted tote. Contact stations stay 60-90 mm from the imaginary intersection of the straight rim edges. Stop if the curved corner or body interferes.
2. `02-post-key-fit-test.3mf`: print after the plate. Seat its peg fully by hand, checking rotational play and removal. Do not force it. This reproduces the leg's locating key, not its strength.
3. `00-compact-rim-test.3mf`: optional smaller 39.4 x 20 x 17 mm test if you want to verify the new nozzle/profile before the full plate. It checks the rim throat, not full corner placement.
4. `03-leg-U1-print-four.3mf`: contains ONE leg, 110 x 110 x 210 mm, printed upright on its foot on the U1. Print one after the fit tests; test the assembled support before the remaining three. Too tall for the Mini.

The unchanged [revision 01](../revision-01/README.md) preserves the physically tested compact coupon. [Revision 02](../revision-02/README.md) also retains its geometry. Revision 05 is not physically tested; the user's prior manual strength test did not measure a load or validate four-leg stability.

## Fit and printing

Measured tote rim: 15 mm width, 16.5 mm height, approximately 1.8 mm plastic thickness. Fitted throat: 15.4 mm. Full guides: 30 mm long and 12 mm above the 5 mm plate, with 6 mm main walls and continuous external reinforcement. Top entrance flare: 2 mm per side; end entrance ramps: 2 mm long.

Post key: 24 mm across with 2 mm 45-degree corner cuts. Socket: 24.5 mm across; its corner cut is derived as 2 + (2 - sqrt(2)) x 0.25 = approximately 2.14645 mm. This produces 0.25 mm perpendicular clearance on sides and diagonals. The socket has 0.5 mm entry chamfers at both faces. Actual tightness depends on the printed result. Use the revision 04 or 05 key test and leg with this plate; older rounded keys are not claimed compatible. Do not scale the model to tune the fit.

Use the calibrated PETG profile. Starting targets: approximately 2.5 mm shell thickness, at least 1 mm solid top/bottom thickness, and 20% gyroid; use solid regions for the guide walls and roots. Derive counts from the actual extrusion widths and layer heights. For the Mini's 0.2 mm nozzle, retain its calibrated layer settings rather than copying U1 settings. No supports are intended. Inspect sliced toolpaths for continuous guide roots, socket clearance and bed contact before printing. Geometry-only 3MF files contain no printer presets or G-code.

## Stability and assembly limits

The 32 mm post, 110 mm foot and 210 mm rim seat are unchanged. Saddles sit on the 205 mm shoulder and lift off vertically; they are not latched. Lift the tote itself, not the legs or saddles.

Four independent legs are not a braced frame. Before putting the tote over the printer, test all four supports with the empty tote on an empty table. If feet walk or tip under a gentle lateral nudge, revise the support arrangement before use. Cardboard may block drafts but is not assumed to brace the assembly. Keep the full bed travel, cable/PTFE loop, startup/end moves and full print height clear, with cooling vents and controls accessible. Do not put stored items in the elevated tote.

## Digital verification

`build_model.py` generates source-derived STL, geometry-only 3MF, assembly STEP, `validation.json`, and multiple actual-geometry previews. `check_geometry.py` checks the fitted throat, oversize-rim interference, lead-in clearance, exported geometry agreement, matching new key geometry and measured side/diagonal clearance and filled former keyhole regions. Install the pinned Python 3.12 dependencies from `requirements.txt` in a temporary environment under the repository's ignored `.tmp/`.

Run the generator and then `python check_geometry.py --write-report` from this directory to regenerate comparison.json. Omit the flag for read-only checks. The STEP is an assembled representation, not a printable layout. Mesh checks do not replace slicer inspection or physical testing.
