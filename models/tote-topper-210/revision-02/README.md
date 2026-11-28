# Tote Topper 210 - Revision 02

A fully printed, fit-first prototype for supporting an inverted Sterilite 2248 58 qt tote over an A1 mini as a ventilated draft shield. Rim resting plane: **210 mm above the table**. No panels are included. No hardware, wood, or metal posts are required.

## Print first

**Start with `00-compact-rim-test.3mf` on the U1:** 39.4 x 20 x 17 mm. Print flat, channel up, using your calibrated PETG profile with a 0.4 mm nozzle and 0.20 mm layers. This short single-channel gauge reproduces the final guide cross-section. Try it on both straight rim runs beside each corner. It checks channel width and local rim shape, not the complete curved-corner placement or post socket. Do not force it. Continue with the full saddle only after this fits.


1. `01-corner-fit-saddle.3mf` (or STL): print one flat side down, channels up. Try the SAME saddle on all four tote corners, rotating it 90 degrees between corners. The tote must be inverted as it will be used. Its two straight rim sections sit in the two channels; the broad plate bridges beneath the curved corner. The channel stations are 60-90 mm from the imaginary intersection of the straight outer rim edges. No corner radius was assumed. If the curved corner still intrudes into either station, stop and report the contact location.
2. `02-post-key-fit-test.3mf`: test its rounded-square peg through the saddle hole. It should seat fully and come apart by hand without forcing. This reproduces the leg's peg, not the full leg's strength.
3. Optional `shim-0.2mm`, `shim-0.4mm`, `shim-0.6mm`: print flat. Insert a thin tongue beside a loose rim, leaving the thick handle outside the end of the channel. Use only a thickness that slides in freely. These are diagnostic shims; do not force a 0.6 mm shim into the nominal 0.4 mm allowance. Report the smallest useful shim on each corner. The final channel can then be regenerated without loose shims.

Starting fit: measured rim 15 mm wide, 16.5 mm tall, 1.8 mm plastic thickness. The channel is **15.4 mm wide**, walls **12 mm above the seat and 6 mm thick**. The upright and buttress are now one continuous extruded profile with aligned end faces, removing the recessed reinforcement ends. Continuous external triangular buttresses support the lower 9 mm of each guide, leaving only the upper 3 mm unbraced. These replace the initial thin-fin design after the user flagged layer-line weakness. The corner coupon includes these exact reinforced guides. This is an open-top lateral guide, not a hook over the rim. The full 16.5 mm rim height is not enclosed. Nominal rim clearance is 0.4 mm total; physical fit is unverified.

Use the calibrated PETG profile. Fit coupons: 0.2 mm nozzle on Mini at 0.12 mm layers and 0.20 mm first layer, or 0.4 mm nozzle at 0.20 mm layers on U1. The 0.2 mm shim needs one 0.20 mm layer. Starting targets on either nozzle: approximately 2.5 mm shell thickness, at least 1.0 mm solid top and bottom thickness, and 20% gyroid. Derive wall counts from the profile's actual extrusion widths and inspect the sliced result; use solid infill modifiers around the guide walls and their buttresses for the full saddles. Shims will be solid. No generated supports are intended. Inspect sliced channels and thin shims. Do not scale the entire assembly to adjust fit.

## Full supports, after the fit checks

`03-leg-U1-print-four.3mf` contains ONE leg: print one first, then the remaining three after checking its stance and saddle fit. It prints upright on its broad foot, **110 x 110 x 210 mm**, on the U1. It is too tall for the A1 mini. Four identical legs and four saddles make the set. There are no handed parts.

The leg shoulder is at 205 mm. Its 24 mm rounded-square key extends to 210 mm and locates in the 24.5 mm rounded-square saddle hole. The saddle is 5 mm thick, so its seating plane is 210 mm. The guide walls reach 222 mm. The saddle lifts off vertically; it is gravity-seated, not latched. Lift the tote itself, not the legs or saddles.

Post-key corner radius is 2 mm; socket radius is 2.25 mm. This preserves 0.25 mm clearance around the straight sides and corner arcs. The post outer corners also have 2 mm radii.

Features: rounded 110 mm feet, chamfered exposed edges, 32 mm square posts, tapered foot gussets, separate replaceable saddles, and two reserved panel-mount positions on each of two outward-facing post sides. Printed in the supplied upright/flat orientations; no large unsupported roofs. The keyhole pockets include short bridges that need slicer inspection.

Suggested U1 leg settings: calibrated PETG, 0.4 mm nozzle, 0.20 mm layers, six walls, six top/bottom layers, 20% gyroid. Use slicer mass estimates; reported CAD solid volumes are not filament consumption at this infill. No printer profile or sliced G-code is bundled. Import the geometry-only 3MF into your existing profile; do not send an unsliced file to the printer.

## Future sheets, deliberately minimal

Keyhole entries: 8 mm diameter, neck 4.4 mm wide, with a wider hidden pocket behind a 2 mm retaining face. Mount center heights are 65 and 155 mm. These reserve an interface for future headed studs attached to sheets. No stud or sheet is supplied yet. Keyholes are not proof of structural bracing. Existing filament boxes can sit independently between the posts as draft breaks, clear of moving components and vents; do not count them as bracing.

## Physical validation still required

This is an **unbraced prototype**, not a load-rated frame. Broad feet and the tote locating channels reduce movement but do not prove resistance to a bump, lifting, slippery tabletop, or a tipped leg. After coupon fit, test one complete leg; before placing the tote over the printer, test all four on an empty table with the empty tote. If legs walk or tilt under a gentle lateral nudge, stop and add connecting rails or table restraint before use. Never put stored items in the elevated tote. The final assembled footprint and printer clearance have not been measured.

Check the full moving-bed envelope and the cable/PTFE loop at full Z height, including startup/end moves. The user's 210 mm clearance observation is provisional. This is intended to block drafts while remaining ventilated, not form a heated sealed chamber. Keep controls and cooling vents accessible.

## Files and digital checks

- `compact-test-preview.png`: actual CAD view of the smaller first test.
- `preview.png`: rendering of actual CAD geometry.
- `tote-topper-210-assembly.step`: editable assembly of one leg and saddle; not a print layout.
- `build_model.py`: parametric source; `render_preview.py`: CAD-surface renderer.
- `requirements.txt`: pinned runtime and formatter dependencies for Python 3.12.
- `validation.json`: per-part valid CAD solids, watertight STL meshes, bounding boxes/build-volume checks and zero unintended leg/saddle overlap.

The full legs and coupons have been digitally generated; physical fit, strength, stability, PETG behavior and toolpath previews have not been tested. Print the corner coupon before the full set.

Baseline: the unchanged revision-01 directory contains the original Tote Topper source and exports. Existing box models and printer settings were not changed.

## Revision 02 delta and baseline

The unchanged [revision 01](../revision-01/README.md) preserves the version whose compact coupon the user tested successfully. Only that 18 mm channel coupon has physical evidence: nearly perfect fit, slight rotational play, and no break during the user's manual strength test. No quantified load was measured.

This revision retains the 15.4 mm throat, 12 mm guide height, 30 mm full channels and post-key interface. Top lead-ins widen locally by 1 mm on each side; two-millimeter entrance ramps and larger rounded ends ease insertion. The plate boundary is trimmed to the guide ends, giving a 102 x 102 mm footprint. Bottom perimeter chamfers are applied after joining the guides and plate. Revision 02 has not been physically tested.

Next print: `01-corner-fit-saddle.3mf` and `02-post-key-fit-test.3mf`. If switching from the successful U1 profile to the Mini's 0.2 mm nozzle, test this revision's compact coupon first. Keep effective shell thickness, not the same wall count; inspect the sliced guide roots and socket. Do not print four full legs yet.
