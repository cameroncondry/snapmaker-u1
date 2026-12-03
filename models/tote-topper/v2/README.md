# Tote Topper V2

Open the [A1 Mini project](<Tote Topper V2 - A1 Mini.3mf>) for the 0.2 mm nozzle and diagonal legs, or the [U1 project](<Tote Topper V2 - U1.3mf>) for the 0.4 mm nozzle. The Mini keeps the previous V2 project's High Temp Plate selection, the `0.10 Optimal 02 - CM` process and `BBL PETG HF 02 - CM` filament. The U1 keeps the V2 Snorca presets: `Snapmaker U1 SnOrca - CM - Community`, `0.16 Optimal PETG 04 - CM`, and `BBL PETG Basic 04 - CM` on all four tools. Both projects use fill multiline 1 and start all objects on tool 1. Both layouts place a 5 mm outer brim on each leg.

| Position | Plate | Contents and use |
| --- | --- | --- |
| 1 | Starter kit - pin fits and cardboard | Left to right, Perfect (one line, −0.10 mm total shaft clearance), Snug (two lines, +0.10) and Loose (three lines, +0.20). The kit includes one Snug key, pusher and cardboard gauge. All six objects are printable. |
| 2 | Top plate | Fit the corner plate on the tote. |
| 3 | Vent foot | Fits either board size and leaves a 25.2 mm air gap. |
| 4 / 5 | Low foot - 2.75 / 1.75 mm board | Matching grooves extend to the 3.6 mm sole. |
| 6 | One corner - Perfect hardware | Two Snug keys and four one-line Perfect pins. Confirm the new pin in both printed keys before running this plate. |
| 7 / 8 | One corner - Snug / Loose hardware | Two matching keys and four matching pins per corner. |
| 9 / 10 | Leg - 2.75 / 1.75 mm board | Choose one side-printed leg. Actual slots are 2.75 and 1.70 mm respectively. |
| 11 | Pin width test | Earlier reference pins, left to right: Perfect, Snug, Loose. One, two and three head lines respectively, each 0.42 mm deep. |
| 12 | Pin interference and bump test | Earlier four 0.42 mm-deep dotted pins. Left to right: −0.10, −0.20, Snug with 1.5× bump, Snug with 2× bump. |
| 13 | Perfect pin confirmation | One current production Perfect. Use the same part again if this test passes. |

Each complete corner takes one leg, one foot, one plate, two keys and four pins. A full frame needs four corners and one shared pusher. Individual 3MF/STL spares are in [parts](parts). Editable geometry, STEP assemblies and previews are in [cad](cad). Dimensions and the reason for each fit are in [DESIGN.md](../../../DESIGN.md).

## Changed objects for manual import

The head marks deepen from 0.42 to 0.54 mm on all three production pins. Fit dimensions change on [Snug](parts/pin-snug.3mf) and [Loose](parts/pin-loose.3mf). The shaft and peak widths are 4.90/5.76 mm for Perfect, 4.70/5.76 for Snug and 4.60/5.56 for Loose. The starter kit and corner hardware plates use these production meshes. The [one-line Perfect](parts/pin-perfect.3mf) retains the fit geometry from the last confirmation. Previously printed Perfect pins are interchangeable. Plates 11 and 12 retain the earlier calibration hardware.

## Assembly

Insert a key into the foot and pin it. Slide the leg over the other half until its shoulder seats and install the second pin. Insert the upper key through the underside of the top plate, pin it, then seat the plate on the leg and pin the leg. At the foot and plate, slide the pin flat along the floor of the opening, with its broad face parallel to the deck. Push the head flush. To release it, press the pusher against both fork tips from the far side. Check this on the bench with the tote lifted. Remove the protruding key before stacking plates.

## Rolling print queue

1. **Hardware.** Use the four Perfect pins already planned. Plate 6 also includes two Snug keys. Select only the additional key you need if hardware is already printed.
2. **U1.** Print one vent foot from plate 3, or the low foot matching your board. Test the key, pin and pusher in the foot.
3. **U1.** Use the revised top plate from plate 2. Check through-pin alignment with the key fully seated and 12.60 mm projecting below the plate.
4. **First corner.** Reuse the printed leg. Assemble one foot, one leg, one top plate, two keys and four pins. Try the plate at all four rim corners, then lift the tote and check that the foot stays in place.
5. **Remaining corners.** Once the first corner passes, print three more sets. On the Mini, print one leg at a time with its saved diagonal orientation and 5 mm brim. Fit the cardboard after checking the whole frame.

## Digital checks

[Mesh dimensions](validation/mesh-checks.json), [assembly and pin fits](validation/fit-checks.json), [FDM wall and angle screen](validation/fdm-screen.json), [prior U1 paths for unchanged parts](validation/layer-witnesses.json) and [prior estimates for unchanged parts](validation/slices.json). The CAD checks both guide cheeks, pusher access, and stacking of two unpinned plates. The continuous insertion sweep uses a free-fit reference; the revised pins have local closure and seated-envelope checks. The 1.5 mm wall screen flags the tip of an engraved numeral on the gauge, outside both gripping surfaces. Both native slices retain the two label outlines. The roof of the upright key includes a short intentional bridge, up to 3.14 mm between supports. The mesh tests measure the head markings, straight pin ramps, working channel widths and bilateral fork clearance. The wall screen measured a 2.07 mm minimum on the plate. The engraved heads measure 1.35 mm locally on Perfect and Snug and 1.12 mm on Loose, below the 1.5 mm screening threshold. Those readings fall at the tally cuts on the exposed head face. The plate's eight horizontal stops each bridge 3.70 mm at Z 12.60; those are its only flagged overhangs. Inspect the first paths forming the stops in your slicer preview. The CAD assembly exports show the pins at their relaxed dimensions; the fit checks model the prongs moving inward. Actual seated flex and forces require a print. Inspect the key crown for PETG sag during the pin comparison. The structure and the assembled tote still need physical testing.

Two bare plates stack to **37.2 mm**. See the [stacked plates](cad/stacked-plates.png), [pinned plate section](cad/plate-pin-section.png), and [per-plate layout checks and object checks](validation/project-checks.json).

The archived estimates for unchanged parts use the 0.4 mm Snapmaker PETG / 0.20 Quality preset (two walls, 15% infill). Earlier Mini estimates used 0.2 mm / 0.12 Draft with the saved PETG HF material overrides. Full legs use a 5 mm brim. Match shell and skin thickness, material and orientation for a nozzle comparison.

## Reopening a rebuilt project

On macOS the builder checks Bambu Studio's recovery records for the Mini project's exact path and warns if the recorded process is still present. A newer file on disk can coexist with an older open window. Use **Save Project As** for edits you want to keep, or close the old window and choose **Don't Save**. Reopen the delivered project and check the last plate's name and objects against the table above. At handoff, reopen the archive on disk for verification and report the last plate and object count.

## Reproduce

From the U1 repository root, run the setup once, then generate the geometry, inspect fits, and screen the delivered orientation. Project generation and archive verification run without launching a slicer. The wall screen emits its report and a nonzero exit for the documented screen exceptions. The optional standalone slice tool invokes desktop app binaries, which can trigger macOS dialogs. Use existing G-code for toolpath checks when working alongside desktop users.

```sh
# Set up the pinned CAD and inspection tools.
bash models/tote-topper/tools/setup.sh

# Regenerate geometry and all editable STEP assemblies.
.tmp/skill-trials/cq/bin/python models/tote-topper/v2/cad/build.py

# Verify actual interfaces and fit, then inspect wall and overhang witnesses.
.tmp/skill-trials/cq/bin/python models/tote-topper/v2/cad/verify.py
.tmp/skill-trials/khana-env/bin/python models/tote-topper/v2/cad/screen.py

# Write both named-plate projects, then inspect their archives directly.
python3 models/tote-topper/v2/cad/projects.py
python3 models/tote-topper/v2/cad/verify_projects.py
```

To adopt new settings, pass `--mini-baseline "/path/to/mini.3mf"` or `--u1-baseline "/path/to/u1.3mf"` to both project commands. Generation otherwise carries forward each delivered project's settings. Verification compares U1 settings byte for byte and all Mini settings after applying the approved fill_multiline override of 1.
