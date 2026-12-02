# Tote Topper V2

Open the [A1 Mini project](<Tote Topper V2 - A1 Mini.3mf>) for the 0.2 mm nozzle and diagonal legs, or the [U1 project](<Tote Topper V2 - U1.3mf>) for the 0.4 mm nozzle. The Mini uses the saved prepared project's printer, process, filament and bed settings, including the `0.10 Optimal 02 - CM` process and `BBL PETG HF 02 - CM` filament. The U1 keeps the V2 Snorca presets: `Snapmaker U1 SnOrca - CM - Community`, `0.16 Optimal PETG 04 - CM`, and `BBL PETG Basic 04 - CM` on all four tools. Both projects use fill multiline 1 and start all objects on tool 1. Both layouts place a 5 mm outer brim on each leg.

| Position | Plate | Contents and use |
| --- | --- | --- |
| 1 | Starter kit - pin fits and cardboard | Left to right, Perfect (one line, −0.12 mm per face), Snug (two lines, +0.10) and Loose (three lines, +0.20). The kit includes one Snug key, pusher and cardboard gauge. All six objects are printable. |
| 2 | Top plate | Fit the corner plate on the tote. |
| 3 | Vent foot | Fits either board size and leaves a 25.2 mm air gap. |
| 4 / 5 | Low foot - 2.75 / 1.75 mm board | Matching grooves extend to the 3.6 mm sole. |
| 6 | One corner - Perfect hardware | Two Snug keys and four one-line Perfect pins. Confirm the new pin in both printed keys before running this plate. |
| 7 / 8 | One corner - Snug / Loose hardware | Two matching keys and four matching pins per corner. |
| 9 / 10 | Leg - 2.75 / 1.75 mm board | Choose one side-printed leg. Actual slots are 2.75 and 1.70 mm respectively. |

Each complete corner takes one leg, one foot, one plate, two keys and four pins. A full frame needs four corners and one shared pusher. Individual 3MF/STL spares are in [parts](parts). Editable geometry, STEP assemblies and previews are in [cad](cad). Dimensions and the reason for each fit are in [DESIGN.md](../../../DESIGN.md).

## Changed objects for manual import

Only the [one-line Perfect pin](parts/pin-perfect.3mf) changed. Import it into a personal project for the final fit test. The complete projects also carry the new plate order and the Mini fill setting. Keep the [three-dot pin](parts/pin-interference-010.3mf) as the physical comparison. Both use the same key and pusher.

## Assembly

Insert a key into the foot and pin it. Slide the leg over the other half until its shoulder seats and install the second pin. Insert the upper key through the underside of the top plate, pin it, then seat the plate on the leg and pin the leg. At the foot and plate, slide the pin flat along the floor of the opening, with its broad face parallel to the deck. Push the head flush. To release it, press the pusher against both fork tips from the far side. Check this on the bench with the tote lifted. Remove the protruding key before stacking plates.

## Rolling print queue

1. **Mini.** On Starter kit, select only the one-line Perfect pin and print it in the same PETG HF used for the three-dot pin.
2. **Bench.** Try the same cooled pin in the Mini-printed and U1-printed keys. Compare each with the three-dot pin for snap, forward travel beyond center and seated movement.
3. **Release.** Check that the prongs reopen and the pusher releases the pin cleanly after five cycles. Stop if a key spreads or a pin sticks.
4. **U1.** If the bench check passes and the U1 will make the pins, print one Perfect on the production spool and check it in the assembled foot before printing the corner hardware.
5. **One corner.** Use two Snug keys and four accepted pins. Check rim fit and cardboard grip with one full leg before making the other three.

## Digital checks

[Mesh dimensions](validation/mesh-checks.json), [assembly and pin fits](validation/fit-checks.json), [FDM wall and angle screen](validation/fdm-screen.json), [prior U1 paths for unchanged parts](validation/layer-witnesses.json) and [prior estimates for unchanged parts](validation/slices.json). The CAD verifies independent support on each side of the key, insertion and pusher approach, and stacking of two unpinned plates. The 1.5 mm wall screen flags the tip of an engraved numeral on the gauge, outside both gripping surfaces. Both native slices retain the two label outlines. The roof of the upright key includes a short intentional bridge, up to 3.14 mm between supports. The marks on all six pins were checked in sections from the exported meshes. The wall screen flags localized 1.14 mm material at the line recesses and 1.36 mm at the three-dot head. These points are on the head, away from the spring and seating shoulder. Their current toolpaths and physical readability are pending. Inspect the key crown for PETG sag during the pin comparison. The structure and the assembled tote still need physical testing.

Two bare plates stack to **37.2 mm**. See the [stacked plates](cad/stacked-plates.png), [pinned plate section](cad/plate-pin-section.png), and [per-plate layout checks and object checks](validation/project-checks.json).

The archived estimates for unchanged parts use the 0.4 mm Snapmaker PETG / 0.20 Quality preset (two walls, 15% infill). Earlier Mini estimates used 0.2 mm / 0.12 Draft with the saved PETG HF material overrides. Full legs use a 5 mm brim. Match shell and skin thickness, material and orientation for a nozzle comparison.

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
