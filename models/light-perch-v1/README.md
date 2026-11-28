# U1 light perch — V1 prototype

A round PETG tray for the 132.5 mm lamp base, two swing-away retaining tabs, and a separate deep square socket. This is a reviewable prototype; geometric checks do not establish load capacity or fit on the real lamp/rack. No physical test has been performed.

## Files

- `preview.png`: assembled and exploded concept views; hardware and lamp omitted.
- `tray.stl`: print one, flat underside on the plate.
- `socket_print_orientation.stl`: print one, broad flange on the plate, sleeve pointing up.
- `retaining_tab_print_2.stl`: print two copies, flat on the plate.
- `socket_fit_20.79mm.stl`, `socket_fit_20.99mm.stl`, `socket_fit_21.19mm.stl`: alternative short fit coupons; the number is the inside width, not the clearance.
- `lamp_fit_ring_134mm.stl`: low-material check around the widest part of the base, including its felt edge.
- `light_perch_assembly.step`: editable solids in assembled positions. The metal upright, lamp, and screws are not included.
- `build_model.py`: parameterized CadQuery source; all dimensions are millimeters.
- `render_preview.py`: renders the CAD geometry into the preview with a CPU depth buffer.
- `validation.json`: mesh dimensions and automated geometry-check results.

## Measurements supplied

| Item | Measurement |
|---|---:|
| Square bar, including capped end | 20.49 mm |
| Top of first hole below capped end | 18 mm |
| Top of second hole below capped end | 78 mm |
| Hole diameter | 9 mm |
| Spool rod outer diameter | 17 mm |
| Lamp base diameter / height | 132.5 / 32 mm |
| Bar to DIY top hat | approximately 100 mm |
| Wall to bar | approximately 70 mm |
| Material | PETG |

Lamp mass and maximum load moment are unknown. The exact reference face for the 70 and 100 mm distances remains unspecified. For planning, both are conservatively treated as distances from the upright center; confirm against the full printed envelope before installation.

## V1 geometry and assumptions

- Tray inside diameter: 134 mm (0.75 mm nominal radial clearance); round tray outside diameter: 140 mm.
- Floor: 6 mm; lip: 14 mm above the floor, 3 mm thick.
- Side pivot towers extend the overall width to 160 mm; the tabs need additional swing clearance when open.
- Tray center: 10 mm forward of the bar, away from the wall. In assembly coordinates, +Y is forward and X runs between the two uprights.
- The round tray reaches 60 mm behind and 80 mm ahead of the bar center. Closed pivot towers reach 80 mm toward the printer, leaving about 20 mm if the reported 100 mm is measured from the bar center to the cover at this elevation. The estimated rear gap is 10 mm with a 70 mm center-to-wall distance. These are layout estimates, not measured installed clearances.
- Sleeve: 60 mm engagement, 20.99 mm square bore, 4.5 mm nominal walls. The capped bar seats against the underside of the 6 mm mounting flange. The lamp bottom is therefore 12 mm above the capped bar top.
- Spool-rod openings lie on the left/right faces. They provide 22 mm width around the 17 mm rod, centered on the first hole (22.5 mm below the cap). Pointed roofs avoid a large flat bridge when the socket prints flange-down. The second hole remains below the sleeve.
- Spool mounting hardware is assumed to have no washer/shoulder larger than 17 mm. Check the actual assembly. Sleeve wall thickness adds 4.5 mm outside the original bar face: a larger shoulder, tool access, or screw-length restriction can require adjustment.
- The socket slides on before installing the crossbar. The crossbar must be removed to lift this socket off; its clearance openings are not open-bottom slots. The DIY/official top cover's independent crossbar interference is not solved by this part.
- Tabs overlap opposite sides of the lamp's top rim. Their undersides are 32.8 mm above the tray floor, nominally 0.8 mm above the measured base. The photos establish the rim shape but not its exact local height or cord-exit position.
- A 16 mm wide open-top cord notch is on the rear of the tray. Rotate the lamp to align its cord, and check that this neck position still gives the desired lamp reach.
- The sleeve is a slip fit, with no clamp screw or positive lock to the upright. Its depth resists rocking; fit coupons are important. The tabs retain the lamp relative to the tray, not the whole rack relative to the floor.

## Hardware

| Quantity | Hardware | Use |
|---|---|---|
| 4 | M4 × 10 mm socket-head cap screws | Tray to socket flange; heads sit in 8.4 mm counterbores |
| 4 | Standard M4 hex nuts, about 7 mm across flats | Captive pockets underneath socket flange |
| 2 | M3 × 12 mm socket-head cap screws | Rotating tabs |
| 2 | Standard M3 hex nuts, about 5.5 mm across flats | Side-loading slots near the top of each pivot tower |

Use standard hex nuts, not taller locknuts, in these pockets. Check screw head dimensions before printing. No printed threads or heat-set inserts are needed. Hardware is not included in the STEP or preview.

## Fit test and printing

1. Print the 20.99 mm coupon first. It should slide over the cap without force and have little play. Use the 20.79 or 21.19 alternatives if needed. A short coupon checks cross section only; the full sleeve still needs a dry fit along its complete engagement length.
2. Print the 134 mm lamp ring. Confirm that it passes over the widest base/felt edge without pressure. If either fit changes, update `SOCKET_CLEARANCE` or `TRAY_CLEARANCE` in the source and regenerate the full parts; the supplied full socket uses 20.99 mm.
3. Suggested prototype starting settings: PETG, 0.4 mm nozzle, 0.20 mm layers, 5 perimeters, 6 top/bottom layers, 35–40% infill. Use the filament's established temperature/cooling profile. These settings have not been sliced or physically validated.
4. Use the supplied STL orientations. Main features are designed for printing without support; inspect the slicer preview around the small nut-slot bridges and flange nut pockets. A brim may help the socket or tall tray towers if needed. Keep supports out of the square bore.
5. Print two identical retaining tabs. Check their pivot-hole fit before assembly.

## Assembly and check

1. Seat four M4 nuts in the socket flange's underside pockets. Align its openings along the spool rod's axis. The tray cord notch points toward the wall, and the tray center sits forward of the sleeve.
2. Bolt the tray to the flange. Tighten evenly and gently; verify the four screw heads are below the tray floor and the lamp rests flat.
3. Insert each M3 nut through the tower's outward-facing slot. Fit a tab above each tower with an M3 × 12 screw. Adjust friction so tabs can rotate by hand but do not swing loose.
4. With the spool crossbar removed, slide the socket fully over the capped upright. Reinstall the crossbar through the clearance openings if desired, checking its original screw still seats properly.
5. Set the lamp in the tray, route the cable through the notch, and rotate both tabs inward over the rim. Check that they overlap the rim without pressing it down. To remove the lamp, rotate both tabs outward, then lift straight up.
6. Support the lamp by hand while gradually moving the head through the intended range. Stop if the base lifts against the tabs, the sleeve rocks excessively, printed parts flex visibly, or the rack moves. The weight/reach are unknown, so do not treat this prototype as verified unattended support until an appropriate physical stability check has passed.
7. Keep the lamp head and cord clear of the curtain, cover, and printer motion. Recheck fit and screw tightness after initial use.

## Regeneration

From this folder, with Python 3.11 or later:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python build_model.py
```

Adjust the dimensions near the top of `build_model.py`. Regeneration overwrites the generated files in this folder. CadQuery exports the STEP assembly and oriented STLs; trimesh verifies watertightness, winding, connected solids, and positive volume. CAD checks confirm that assembled printed parts do not intersect, the idealized lamp base clears them, and a 17 mm cylindrical spool rod clears the socket. These checks exclude fastener geometry, actual surface tolerances, strength, creep, and rack stability.
