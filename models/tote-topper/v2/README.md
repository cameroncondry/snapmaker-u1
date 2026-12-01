# Tote Topper V2

Open the project for your machine and select a named plate. The [A1 Mini project](<Tote Topper V2 - A1 Mini.3mf>) uses the 0.2 mm nozzle and diagonal leg placement. The [U1 project](<Tote Topper V2 - U1.3mf>) uses the 0.4 mm nozzle. Both are unsliced PETG projects. Review your own process and material selections before printing.

| Plate | Contents |
| --- | --- |
| 01 Cardboard gauges | Width gauges for 2.75 mm corrugated shipping boxes and 1.75 mm spool boxes. |
| 02 Pin comparison | **Left pin 1.14 mm, right pin 0.95 mm** viewed from above with the front of the plate toward you. Includes one Snug key and one pusher. |
| 03 Short joint | One end of each leg, oriented like its full-length print. Two coupons connect with one key and two pins. |
| 04 Top plate | One continuous corner plate. The bare center and all four guide lands are flush at 18.6 mm overall. |
| 05 Vent foot | One 80 mm foot. The bottom of the cardboard sits 25.2 mm above the table. |
| 06 / 07 Leg | One reversible leg. Pick 06 for 2.75 mm board or 07 for 1.75 mm board. Both projects include a 5 mm leg brim. |
| 08 / 09 Low foot | Optional foot with internal tracks down to the 3.6 mm sole. Pick 08 for 2.75 mm board or 09 for 1.75 mm board. |
| 10 / 11 One corner of hardware | Two keys and four 1.14-slit pins. Pick 10 for Snug (0.10 mm per side) or 11 for Loose (0.20 mm per side). Duplicate the 0.95 mm Snug pin from plate 02 if it wins your test. |

Each complete corner takes one leg, one foot, one plate, two keys and four pins. A full frame needs four corners and one shared pusher. Individual 3MF/STL spares are in [parts](parts). Editable geometry, STEP assemblies and previews are in [cad](cad). Dimensions and the reason for each fit are in [DESIGN.md](../../../DESIGN.md).

## Assembly

Insert a key into the foot and pin it. Slide the leg over the other half until its shoulder seats and install the second pin. Insert the upper key through the underside of the top plate, pin it, then seat the plate on the leg and pin the leg. At the foot and plate, slide the pin flat along the floor of the opening, with its broad face parallel to the deck. Push the head flush. To release it, press the pusher against both fork tips from the far side. Check this on the bench with the tote lifted. Remove the protruding key before stacking plates.

## Rolling print queue

1. Select plate 02 and print the two Snug comparison pins, one key and the pusher on the Mini. The narrow test pin has a 0.95 mm working slit. The reference pin uses 1.14 mm. Their exterior and central detent match.
2. Print both short joint coupons and the width gauges. Test the pins in the same coupon and key. Check that the prongs relax in their pocket and the pusher frees each pin. Then fit real 2.75 and 1.75 mm cardboard. The gauge notches mean nominal, +0.15 and +0.25 mm. The production grooves use +0.25.
3. Test the two failure sites on separate intact coupons. Pull the pinned joint axially. Bend a fitted cardboard edge outward on a fresh coupon. Inspect the socket lips, groove roots and visible layer seams. Record the first fracture location. Repeat the winning coupon on the U1 using the intended production spool.
4. Print one bare plate. Test every molded rim corner, installed key balance and hand access to the pin and pusher. Use the pusher with the tote lifted. Print one foot and one leg to complete the first corner. Check the chosen ventilation gap and a full sweep of the printer bed, cables and tubes.
5. After the first corner passes, print the remaining three. Stack bare plates in the same orientation. Check the assembled frame for rocking and racking when pushed gently from one leg.

## Digital checks

[Mesh dimensions](validation/mesh-checks.json), [assembly and pin fits](validation/fit-checks.json), [FDM wall and angle screen](validation/fdm-screen.json), [nearby U1 toolpaths](validation/layer-witnesses.json) and [slicer estimates](validation/slices.json). The CAD verifies independent support on each side of the key, insertion and pusher approach, and stacking of two unpinned plates. The roof of the upright key includes a short intentional bridge, up to 3.14 mm between supports. Inspect it for PETG sag when testing both pin slits. The structure and the assembled tote still need physical testing.

The U1 reference slice estimates **118.38 g** for one vent-foot corner with a 2.75 mm board leg and Snug hardware. Two bare plates stack to **37.2 mm**. See the [stacked plates](cad/stacked-plates.png), [pinned plate section](cad/plate-pin-section.png), and [per-plate native slicer checks](validation/project-checks.json).

Offline U1 estimates use the 0.4 mm Snapmaker PETG / 0.20 Quality preset (two walls, 15% infill). Mini estimates use 0.2 mm / 0.12 Draft with the saved PETG HF material overrides. Full legs use a 5 mm brim. Match shell and skin thickness, material and orientation for a nozzle comparison.

## Reproduce

From the U1 repository root, run the setup once, then generate the geometry, inspect fits, screen the delivered orientation and slice offline. The wall screen emits its report and a nonzero exit for the documented screen exceptions. The slice step requires the local desktop CLI profiles and sibling calibration file identified in [dry_slice.py](../tools/dry_slice.py).

```sh
# Set up the pinned CAD and inspection tools.
bash models/tote-topper/tools/setup.sh

# Regenerate geometry and all editable STEP assemblies.
.tmp/skill-trials/cq/bin/python models/tote-topper/v2/cad/build.py

# Verify actual interfaces and fit, then inspect wall and overhang witnesses.
.tmp/skill-trials/cq/bin/python models/tote-topper/v2/cad/verify.py
.tmp/skill-trials/khana-env/bin/python models/tote-topper/v2/cad/screen.py

# Slice locally and inspect emitted extrusion paths.
python3 models/tote-topper/tools/slice_release.py models/tote-topper/v2
python3 models/tote-topper/v2/cad/layers.py

# Write and reopen both named-plate printer projects using the offline CLIs.
python3 models/tote-topper/v2/cad/projects.py
python3 models/tote-topper/v2/cad/verify_projects.py
```
