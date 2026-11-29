---
name: fdm-design-review
description: Review new or revised FDM-printable CAD for functional parts and assemblies, from design iteration through export and pre-print handoff. Use for printable models, joint fit, orientation, or part-specific calibration across FDM printers, including the Snapmaker U1 and Bambu Lab A1 Mini.
---

# FDM design review

Read the target project's CAD instructions when present, the latest model source, and the user's physical results. Use this review during design and again on the delivered geometry. A review-only request ends with findings and proposed changes.

## Protect the fit during iteration

- Identify the interfaces that already work. Record their measured dimensions and the intended printer, nozzle, material and orientation. For a preserved part, compare the delivered file against the successful baseline. Change the surrounding geometry independently.
- Trace assembly, load transfer, retention and removal. Check access with neighboring parts installed. For a resilient latch, check its free shape in the seated pocket, the ramp on withdrawal and the available space while it flexes. Rigid intersections can identify where bending is required; release force and cycle life need a coupon.
- Use cross-sections of the actual solid to inspect the thinnest ligament, bearing shoulder and any cut approaching a socket. Compare interventions against the original using the same slicer settings. Carry an improvement forward when it benefits the named use.

## Dimension a fit so it can be tuned

- Name each clearance by interface, reference surface and unit. For a square plug or round shaft with per-side clearance c and a protected opening of width D, set the male width to D - 2c. For 45-degree corner flats offset each face along its normal too. Measure the resulting gap on the actual solid.
- Keep radial/side fit, axial floor relief, entry bevels, spring travel, detent pocket clearance and card/panel thickness separate. State which dimensions follow each parameter. When a user changes a fit, rebuild its full part and matching coupon, and check the interfaces that were meant to stay fixed.
- Treat a 0.10 mm per-side sliding fit as a coupon candidate on a tuned machine. Test with the actual nozzle, polymer and orientation before calling it a friction fit. For a vertically loaded joint, give the load a bearing face and measure its area.

## Check edges, walls and orientation

- Trace exposed edges, transitions, slot mouths, hole entries and the bed face. Choose an edge break or guided entry that leaves the fitted throat and seating land intact. Retain a radius where a flexure needs a smooth root. Record intentional exceptions and show their location on the exported part.
- For functional PETG, start a printability screen at 1.5 mm wall thickness and 45 degrees of downward overhang from vertical, measured in the delivered print orientation. Adjust for feature function and actual extrusion width. Report the coordinates and adjacent faces of a failing sample. Check the section and sliced perimeters there; distinguish a tapered edge from the wall carrying a load.
- Convert shell targets into whole toolpaths using actual extrusion width. For example, a 1.6 mm shell takes about four 0.42 mm paths or eight 0.22 mm paths. Inspect the sliced thin feature itself. A solid skin target of 1.0 mm takes five 0.20 mm layers or nine 0.12 mm layers. These are starting examples; choose targets for the load and orientation.
- Review first-layer contact after pockets and chamfers have been cut. Inspect layers around narrowing openings, roof closures and changes in bearing area. For stiffness comparisons, record shell and skin thickness in millimeters alongside infill.

## Verify the output the user will print

- Use the target's installed machine and nozzle profile and a named material/process. For a fit-critical joint, slice the coupon in the production orientation. Keep changes to benchmark settings local to the dry slice.
- Measure the exported solid and reimported mesh. For an assembly, probe clearance through insertion, full seating and removal. Confirm intentional bearing contact independently of zero interference.
- Compare emitted print height and first-layer footprint with the mesh and usable bed, including the actual brim or skirt. Confirm the support setting and inspect generated extrusion features. If a long move is labelled as a bridge, inspect the underlying layer to measure the unsupported interval.
- Hand back the printable file, the measured result, any unresolved finding and the smallest physical check that decides it. For cross-printer fit, measure cooled same-printer pairs first. Cross-pair them when interchangeability matters. Keep observed process error separate from modeled clearance.

## Interpret a fit coupon

- Record the cooled male and female measurements separately, at the working throat and above the first-layer flare. Measure both XY directions. For example, a 24.50 mm opening and a 24.30 mm plug give 0.10 mm per face when centered. Measure axial bottoming separately.
- Match the coupon's bed face, in-plane angle, seam location, shell settings and material to the full part. Inspect a tight entrance for elephant foot or seam buildup before changing the entire fit. If the error persists through the straight section, compare the measured opening and plug to CAD to identify which surface needs adjustment.
- Check the part at the speed used for the real feature. An error confined to one joint supports a local CAD adjustment. Consistent error across independent reference coupons warrants checking the printer's extrusion or dimensional calibration. Keep any machine or filament profile change under the owner's control.
