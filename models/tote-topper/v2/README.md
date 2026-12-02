# Tote Topper V2

Open the [A1 Mini project](<Tote Topper V2 - A1 Mini.3mf>) for the 0.2 mm nozzle and diagonal legs, or the [U1 project](<Tote Topper V2 - U1.3mf>) for the 0.4 mm nozzle. These layout files carry machine identity, bed dimensions and a 5 mm outer brim on each leg. The process and filament name fields are blank. Select your tuned process, filament and actual bed in the slicer. The process and filament presets described under Digital checks apply to offline validation.

| Position | Plate | Contents and use |
| --- | --- | --- |
| 1 | Pin experiment and cardboard fit | Three marked pins left to right, Perfect (0.00), interference (−0.05), interference (−0.10 mm per face). One, two and three recessed bars identify them after removal. The gauge behind them is labeled with its 2.75 and 1.70 mm slots. |
| 2 | Key, pin fits and pusher | One Snug key and pusher. Front row from left: Loose +0.20, Snug +0.10 (1.14 slit), Snug +0.10 (0.95 slit). The marked row repeats all three experiments. Use existing pieces or skip duplicates you already have. |
| 3 | Top plate | Fit the reusable corner plate on the tote. |
| 4 | Vent foot | Fits either board size and leaves a 25.2 mm air gap. |
| 5 / 6 | Low foot - 2.75 / 1.75 mm board | Alternative to the vent foot. Matching grooves extend to the 3.6 mm sole. |
| 7 / 8 | One corner - Snug / Loose hardware | Choose one set. Two keys and four original pins, +0.10 or +0.20 mm. If a trial pin wins, substitute it from the individual parts. |
| 9 / 10 | Leg - 2.75 / 1.75 mm board | Choose one side-printed leg. Actual slots are 2.75 and 1.70 mm respectively. |

Each complete corner takes one leg, one foot, one plate, two keys and four pins. A full frame needs four corners and one shared pusher. Individual 3MF/STL spares are in [parts](parts). Editable geometry, STEP assemblies and previews are in [cad](cad). Dimensions and the reason for each fit are in [DESIGN.md](../../../DESIGN.md).

## Assembly

Insert a key into the foot and pin it. Slide the leg over the other half until its shoulder seats and install the second pin. Insert the upper key through the underside of the top plate, pin it, then seat the plate on the leg and pin the leg. At the foot and plate, slide the pin flat along the floor of the opening, with its broad face parallel to the deck. Push the head flush. To release it, press the pusher against both fork tips from the far side. Check this on the bench with the tote lifted. Remove the protruding key before stacking plates.

## Rolling print queue

1. **Mini, first plate.** Use the same PETG HF, orientation and calibrated process as the last pins. Cool and lift the gauge by each board edge. It should hold at rest and release with a light shake. Check a second edge on the thin Inland board.
2. **Mini, key and pusher.** Use your existing Snug key and pusher, or select them on the second plate. In the same bare key compare your 0.95 mm slit control, then the one-, two- and three-bar pins. Check for a distinct seat, resistance to pushing past center, and release with the pusher. Stop at binding, closed tips or whitening. Repeat five insertions on the best candidate and check springback.
3. **Bench, assembled joint.** Try the winner in the key and a reusable plate or foot. Check flush seating, rattle and pusher access. A bare key has a detent in both directions. The housing gives the pin head a positive end stop.
4. **U1, confirm on the production spool.** Select the winning pin on plate one, print the gauge and a Snug key, and repeat the fit check in one foot before choosing production hardware.
5. **One complete corner.** Print the selected leg and assemble a corner. Confirm full-length cardboard grip, rim fit and positioning before printing the remaining legs, one per job.

## Digital checks

[Mesh dimensions](validation/mesh-checks.json), [assembly and pin fits](validation/fit-checks.json), [FDM wall and angle screen](validation/fdm-screen.json), [nearby U1 toolpaths](validation/layer-witnesses.json) and [slicer estimates](validation/slices.json). The CAD verifies independent support on each side of the key, insertion and pusher approach, and stacking of two unpinned plates. The 1.5 mm wall screen flags the tip of an engraved numeral on the gauge, outside both gripping surfaces. Both native slices retain the two label outlines. The roof of the upright key includes a short intentional bridge, up to 3.14 mm between supports. The pin screen also flags a 0.14 mm sliver where a recessed head mark meets the outer chamfer. The head retains 3.175 mm of material beneath the mark. Check that the head markings are distinguishable after printing. Inspect the key crown for PETG sag during the pin comparison. The structure and the assembled tote still need physical testing.

Two bare plates stack to **37.2 mm**. See the [stacked plates](cad/stacked-plates.png), [pinned plate section](cad/plate-pin-section.png), and [per-plate layout checks and available slice evidence](validation/project-checks.json).

Offline U1 estimates use the 0.4 mm Snapmaker PETG / 0.20 Quality preset (two walls, 15% infill). Mini estimates use 0.2 mm / 0.12 Draft with the saved PETG HF material overrides. Full legs use a 5 mm brim. Match shell and skin thickness, material and orientation for a nozzle comparison.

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
