# Tote Topper 210 - Revision 03

Current prototype for a ventilated draft shield using an inverted Sterilite 2248 58 qt tote. The rim seating height remains 210 mm. No panels or mounting features are included.

## What changed

- Planar 1 mm chamfers replace the rounded vertical channel-end transitions. The inner top lead-ins remain angled, locally widening the entrance without opening the fitted throat.
- Plate outline corner radii are 2.25 mm, matching the socket's radius. The guide footprint is clipped to the rounded plate outline so flush ends remain supported. The post/key geometry is unchanged.
- Legs are plain: the keyhole openings and their hidden pockets are removed.
- Diagnostic shims are omitted. The successful fit test does not indicate a need for them; the archived shims are square-ended clearance gauges, not structural spacers.

## Files and next tests

1. `01-corner-fit-saddle.3mf` (or STL): print one plate on the Mini, flat bottom down and channels up. Overall size 102 x 102 x 17 mm. Try both channels on all four corners of the inverted tote. Contact stations stay 60-90 mm from the imaginary intersection of the straight rim edges. Stop if the curved corner or body interferes.
2. `02-post-key-fit-test.3mf`: print after the plate. Seat its peg fully by hand, checking rotational play and removal. Do not force it. This reproduces the leg's locating key, not its strength.
3. `00-compact-rim-test.3mf`: optional smaller 39.4 x 20 x 17 mm test if you want to verify the new nozzle/profile before the full plate. It checks the rim throat, not full corner placement.
4. `03-leg-U1-print-four.3mf`: contains ONE leg, 110 x 110 x 210 mm, printed upright on its foot on the U1. Print one after the fit tests; test the assembled support before the remaining three. Too tall for the Mini.

The unchanged [revision 01](../revision-01/README.md) preserves the physically tested compact coupon. [Revision 02](../revision-02/README.md) also retains its geometry. Revision 03 is not physically tested; the user's prior manual strength test did not measure a load or validate four-leg stability.

## Fit and printing

Measured tote rim: 15 mm width, 16.5 mm height, approximately 1.8 mm plastic thickness. Fitted throat: 15.4 mm. Full guides: 30 mm long and 12 mm above the 5 mm plate, with 6 mm main walls and continuous external reinforcement. Top entrance flare: 1 mm per side; end entrance ramps: 2 mm long.

Post key: 24 mm across with 2 mm corner radii. Socket: 24.5 mm across with 2.25 mm corner radii. Nominal clearance remains 0.25 mm per side and around the corner arcs; actual tightness depends on the printed result. Do not scale the model to tune the fit.

Use the calibrated PETG profile. Starting targets: approximately 2.5 mm shell thickness, at least 1 mm solid top/bottom thickness, and 20% gyroid; use solid regions for the guide walls and roots. Derive counts from the actual extrusion widths and layer heights. For the Mini's 0.2 mm nozzle, retain its calibrated layer settings rather than copying U1 settings. No supports are intended. Inspect sliced toolpaths for continuous guide roots, socket clearance and bed contact before printing. Geometry-only 3MF files contain no printer presets or G-code.

## Stability and assembly limits

The 32 mm post, 110 mm foot and 210 mm rim seat are unchanged. Saddles sit on the 205 mm shoulder and lift off vertically; they are not latched. Lift the tote itself, not the legs or saddles.

Four independent legs are not a braced frame. Before putting the tote over the printer, test all four supports with the empty tote on an empty table. If feet walk or tip under a gentle lateral nudge, revise the support arrangement before use. Cardboard may block drafts but is not assumed to brace the assembly. Keep the full bed travel, cable/PTFE loop, startup/end moves and full print height clear, with cooling vents and controls accessible. Do not put stored items in the elevated tote.

## Digital verification

`build_model.py` generates source-derived STL, geometry-only 3MF, assembly STEP, `validation.json`, and multiple actual-geometry previews. `check_geometry.py` checks the fitted throat, oversize-rim interference, lead-in clearance, exported geometry agreement, unchanged key geometry and filled former keyhole regions. Install the pinned Python 3.12 dependencies from `requirements.txt` in a temporary environment under the repository's ignored `.tmp/`.

Run the generator and then the check script from this directory. The STEP is an assembled representation, not a printable layout. Mesh checks do not replace slicer inspection or physical testing.
