# Tote Topper V2

Open the [A1 Mini project](<Tote Topper V2 - A1 Mini.3mf>) for the 0.2 mm nozzle and diagonal legs, or the [U1 project](<Tote Topper V2 - U1.3mf>) for the 0.4 mm nozzle. The Mini uses the saved prepared project's printer, process, filament and bed settings, including the `0.10 Optimal 02 - CM` process and `BBL PETG HF 02 - CM` filament. The U1 keeps the V2 Snorca presets: `Snapmaker U1 SnOrca - CM - Community`, `0.16 Optimal PETG 04 - CM`, and `BBL PETG Basic 04 - CM` on all four tools. All objects start on tool 1, including the experiment and starter kit. Both layouts place a 5 mm outer brim on each leg.

| Position | Plate | Contents and use |
| --- | --- | --- |
| 1 | Pin experiment and cardboard fit | Left to right, one dot = 0.00 mm, two dots = −0.05 mm, three dots = −0.10 mm per face. The fourth object is the gauge with 2.75 and 1.70 mm slots. |
| 2 | Starter kit - pin fits and cardboard | Three pins from left to right: Perfect (one line, 0.00), Snug (two lines, +0.10), Loose (three lines, +0.20). One Snug key, one pusher and the same cardboard gauge complete the kit. |
| 3 | Top plate | Fit the reusable corner plate on the tote. |
| 4 | Vent foot | Fits either board size and leaves a 25.2 mm air gap. |
| 5 / 6 | Low foot - 2.75 / 1.75 mm board | Alternative to the vent foot. Matching grooves extend to the 3.6 mm sole. |
| 7 / 8 | One corner - Snug / Loose hardware | Choose one set. Two keys and four original pins, +0.10 or +0.20 mm. If a trial pin wins, substitute it from the individual parts. |
| 9 / 10 | Leg - 2.75 / 1.75 mm board | Choose one side-printed leg. Actual slots are 2.75 and 1.70 mm respectively. |

Each complete corner takes one leg, one foot, one plate, two keys and four pins. A full frame needs four corners and one shared pusher. Individual 3MF/STL spares are in [parts](parts). Editable geometry, STEP assemblies and previews are in [cad](cad). Dimensions and the reason for each fit are in [DESIGN.md](../../../DESIGN.md).

## Changed objects for manual import

Use the complete project for both layouts and, on the Mini, the saved presets. To update a personal project, import the individual geometry files below. Marks are recessed into the outward-facing head end and can be read with the pin installed flush.

| Use | Individual 3MF objects |
| --- | --- |
| Experiment, plate 1 | [0.00, one dot](parts/pin-trial-000.3mf) (new), [−0.05, two dots](parts/pin-interference-005.3mf), [−0.10, three dots](parts/pin-interference-010.3mf) |
| Starter kit, plate 2 | [Perfect, one line](parts/pin-perfect.3mf), [Snug, two lines](parts/pin-snug.3mf), [Loose, three lines](parts/pin-loose.3mf) |
| Reuse existing geometry | [Cardboard gauge](parts/gauge-cardboard.3mf) on both plates. [Key](parts/key-snug.3mf) and [pusher](parts/pin-pusher.3mf) on plate 2. Replace the pins on the two one-corner hardware plates if you want those copies marked too. |

With each revision, list the added or replaced individual objects here so a personal project can be updated without importing the whole layout.

The 0.00 trial and Perfect share the same functional geometry. The owner has yet to test how the revised spring and center detent feel. The earlier [0.95 mm slit control](parts/pin-snug-095.3mf) remains available individually.

## Assembly

Insert a key into the foot and pin it. Slide the leg over the other half until its shoulder seats and install the second pin. Insert the upper key through the underside of the top plate, pin it, then seat the plate on the leg and pin the leg. At the foot and plate, slide the pin flat along the floor of the opening, with its broad face parallel to the deck. Push the head flush. To release it, press the pusher against both fork tips from the far side. Check this on the bench with the tote lifted. Remove the protruding key before stacking plates.

## Rolling print queue

1. **Mini, first plate.** Use the same PETG HF, orientation and calibrated process as the last pins. Cool and lift the gauge by each board edge. It should hold at rest and release with a light shake. Check a second edge on the thin Inland board.
2. **Mini, key and pusher.** Use your existing Snug key and pusher, or select them on the second plate. In the same bare key compare your 0.95 mm slit control, then the one-, two- and three-dot pins. Check for a distinct seat, resistance to pushing past center, and release with the pusher. Stop at binding, closed tips or whitening. Repeat five insertions on the best candidate and check springback.
3. **Bench, assembled joint.** Try the winner in the key and a reusable plate or foot. Check flush seating, rattle and pusher access. A bare key has a detent in both directions. The housing gives the pin head a positive end stop.
4. **U1, confirm on the production spool.** Select the winning pin on plate one, print the gauge and a Snug key, and repeat the fit check in one foot before choosing production hardware.
5. **One complete corner.** Print the selected leg and assemble a corner. Confirm full-length cardboard grip, rim fit and positioning before printing the remaining legs, one per job.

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

To adopt new settings, pass `--mini-baseline "/path/to/mini.3mf"` or `--u1-baseline "/path/to/u1.3mf"` to both project commands. Generation otherwise carries forward each delivered project's settings. Verification with the explicit path compares the complete saved settings payload byte for byte.
