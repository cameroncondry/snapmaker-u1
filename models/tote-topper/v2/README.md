# Tote Topper V2

Open the project for your machine and select a named plate. The [A1 Mini project](<Tote Topper V2 - A1 Mini 0.2 mm.3mf>) uses the 0.2 mm nozzle and diagonal leg placement. The [U1 project](<Tote Topper V2 - U1.3mf>) uses the 0.4 mm nozzle. Both are unsliced PETG projects. Review your own process and material selections before printing.

| Slicer position | Plate title | What to print |
| --- | --- | --- |
| 1 | Top plate | One stackable corner plate, 18.6 mm tall. |
| 2 | Vent foot | Common to both board sizes. Leaves a 25.2 mm air gap. |
| 3 / 4 | Leg - 2.75 mm board / Leg - 1.75 mm board | One reversible leg. Slots are 2.75 mm and 1.70 mm respectively. Both projects place the leg on its side with a 5 mm brim. |
| 5 / 6 | Low foot - 2.75 mm board / Low foot - 1.75 mm board | Optional matching grooves down to the 3.6 mm sole. |
| 7 / 8 | One corner - Snug hardware / One corner - Loose hardware | Two keys and four pins, 0.10 / 0.20 mm per-side key clearance. Production pins have the 1.14 mm slit. Use the 0.95 mm Snug spare if preferred. |
| 9 | Cardboard fit | One gauge engraved with the actual slot widths: 2.75 mm and 1.70 mm. |
| 10 | Hardware fit | Two Snug pins (left 1.14 mm, right 0.95 mm viewed from the front), one Snug key and the shared pusher. |

Each complete corner takes one leg, one foot, one plate, two keys and four pins. A full frame needs four corners and one shared pusher. Individual 3MF/STL spares are in [parts](parts). Editable geometry, STEP assemblies and previews are in [cad](cad). Dimensions and the reason for each fit are in [DESIGN.md](../../../DESIGN.md).

## Assembly

Insert a key into the foot and pin it. Slide the leg over the other half until its shoulder seats and install the second pin. Insert the upper key through the underside of the top plate, pin it, then seat the plate on the leg and pin the leg. At the foot and plate, slide the pin flat along the floor of the opening, with its broad face parallel to the deck. Push the head flush. To release it, press the pusher against both fork tips from the far side. Check this on the bench with the tote lifted. Remove the protruding key before stacking plates.

## Rolling print queue

1. **Mini, Cardboard fit.** Print one gauge in PETG HF. Try two clean edges from each stock, including the Inland board. Lift the cooled gauge by the cardboard and give it a light shake over the bench. Aim for a hold at rest and release with the shake. Record tearing, crushing or a loose edge.
2. **U1, Cardboard fit.** Repeat on the intended leg spool to check the production printer's fit. The short gauge prints with upright groove walls. The side-printed leg has inclined walls, more engagement and more weight. Confirm grip again with the leg. If 1.70 mm binds on Inland, use the passing 2.75 mm stock for the first corner and revisit the thin fit.
3. **Mini, Hardware fit.** Use the pins, key and pusher already printing if available. Compare both pins in the same reusable V2 plate or foot. Inspect the crown in the key, the seated pin, and pusher release.
4. **U1, Hardware fit and first corner.** Print Hardware fit and one reusable Top plate or Vent foot on the production spool. Try the 0.10 mm Snug key and pins. If the key binds, compare one 0.20 mm Loose key and pin from the individual parts. Once the board and hardware fits are settled on the U1, print one matching Leg and just the hardware and structural pieces needed to complete that corner. Use the Low foot only if you want the smaller air gap.
5. **Bench, then the remaining legs.** Try the assembled corner at all four rim positions. Check full-length cardboard grip, straightness, key insertion, pin removal, and machine travel. After that corner passes, print the remaining three, one leg per job.

## Digital checks

[Mesh dimensions](validation/mesh-checks.json), [assembly and pin fits](validation/fit-checks.json), [FDM wall and angle screen](validation/fdm-screen.json), [nearby U1 toolpaths](validation/layer-witnesses.json) and [slicer estimates](validation/slices.json). The CAD verifies independent support on each side of the key, insertion and pusher approach, and stacking of two unpinned plates. The 1.5 mm wall screen flags the tip of an engraved numeral on the gauge, outside both gripping surfaces. Both native slices retain the two label outlines. The roof of the upright key includes a short intentional bridge, up to 3.14 mm between supports. Inspect it for PETG sag when testing both pin slits. The structure and the assembled tote still need physical testing.

Two bare plates stack to **37.2 mm**. See the [stacked plates](cad/stacked-plates.png), [pinned plate section](cad/plate-pin-section.png), and [per-plate native slicer checks](validation/project-checks.json).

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
