# U1 light perch — V2

V2 removes the rotating tabs, their towers, and all M3 hardware. It adds no replacement lamp restraint. The existing 14 mm tray lip remains. The lower socket is now two bolted halves, each printed on its broad outer side with its open channel facing upward.

V1 remains in its original folder for reference. Use the V2 tray and socket together: the mounting pattern changed from 42 × 42 mm to 42 × 17 mm.

## Files

- `preview.png`: assembled and exploded views of the actual CAD geometry.
- `print_orientation.png`: the two lower halves in the supplied printing orientations.
- `tray.stl`: print one, flat underside down.
- `socket_front_side_print.stl`: print one, as supplied, channel up. Outside has round screw-head recesses.
- `socket_rear_side_print.stl`: print one, as supplied, channel up. Outside has hex nut recesses.
- `light_perch_v2_assembly.step`: three editable solids in assembled positions.
- `split_fit_20.99mm_print_2.stl`: print two copies and hold them together around the capped bar; same channel-up orientation as the full socket. Alternate 20.79 and 21.19 mm versions are supplied.
- `lamp_fit_ring_134mm.stl`: optional base-diameter fit check.
- `build_model.py`, `render_preview.py`, `requirements.txt`: adjustable CAD source, geometric checks, and preview renderer.
- `validation.json`: results of CAD, STL, STEP, and nominal fastener-clearance checks.

## Screws and holes

The original 4.5 mm holes were clearance holes for M4 screws. V2 keeps that nominal screw clearance.

| Quantity | Hardware | Location |
|---|---|---|
| 4 | M4 × 10 mm socket-head cap screws | Through tray into nuts in socket flange |
| 2 | M4 × 30 mm socket-head cap screws | Across the two lower socket ears |
| 6 | Standard M4 hex nuts, nominally 7 mm across flats and 3.2 mm thick | Four flange slots and two rear outside pockets |

Screw lengths are measured under the head. These recesses assume nominal 7 mm diameter × 4 mm tall socket heads, not countersunk heads. Round counterbores are 8.4 mm diameter × 4.2 mm deep, with a small chamfer at their mouths. Nut clearances are 7.3 mm across flats; the flange uses side-entry slots. Tall locknuts and washers are not included in the fit model.

Tray holes and cross-bolt holes are round, 4.5 mm nominal. The socket's vertical mounting holes contain that same 4.5 mm circle plus a small 45-degree roof relief, because those axes are horizontal in the supplied side-print orientation. The relief is not a change in screw size.

## Main dimensions

| Feature | V2 value |
|---|---:|
| Lamp base reference | 132.5 mm diameter × 32 mm tall |
| Tray inside / outside diameter | 134 / 140 mm |
| Tray floor / lip height above floor | 6 / 14 mm |
| Tray center offset from bar | 10 mm toward room |
| Bar reference / nominal assembled bore | 20.49 / 20.99 mm square |
| Sleeve engagement below cap seat | 60 mm |
| Sleeve nominal outside section | 34 × 34 mm, excluding ears and flange |
| Each socket half, in print orientation | 60 × 66 × 17 mm |
| Tray mounting pattern | 42 × 17 mm |
| Spool-rod opening | 22 mm around a 17 mm rod |
| First rod-hole center below capped end | 22.5 mm, from supplied 18 mm to hole top + 4.5 mm radius |

The cap seats against the flange underside; the lamp bottom is 12 mm above the capped bar top. The first rod opening splits across the mating plane, so the socket halves can be installed around the upright. This does not resolve interference between the spool crossbar and either printer cover. The second upright hole stays below the sleeve.

The reported 70 mm wall distance and 100 mm cover distance have unspecified reference faces. Treating them as distances from the bar center gives approximately 10 mm behind the round tray and 30 mm toward the cover. Confirm at the actual tray height. No official-cover dimensions were supplied.

## Edge treatment and printing details

- Main exposed tray, notch, flange, sleeve, and ear edges have 0.6 mm chamfers, including the surfaces that touch the bed.
- Screw entries have 0.3–0.4 mm lead-ins; the rod-window mouths have 0.4 mm chamfers. Nut-slot entrances are tapered. Bearing seats and functional flat nut faces remain flat.
- Reentrant roots of the lower ears have 2 mm radii. These are stress-relief transitions, not rounded bed edges.
- The socket uses broad sloping shoulders between its sleeve and flange, without narrow upright ribs.
- Both outside faces are flat from flange to sleeve end. In the supplied orientation, the long direction of the socket lies in the print layers, and the critical square channel opens upward. The square channel does not require a bridge or buried support roof.
- The smaller mounting-hole roofs have 45-degree relief. Flange nut slots still contain approximately 3.4 mm local bridges; counterbores contain small annular ledges. Check those areas in the slicer preview.
- Split channels are intentionally a slip fit around the bar. The two cross-bolts join the shells; they are not intended to crush the bar or force a tight fit.

The reasoning and sources behind these choices are in `DESIGN_REVIEW.md`.

## Print and assembly

1. Start with two copies of the 20.99 mm split-fit coupon. Hold the mating faces together around the capped bar without squeezing them into place. Check both dimensions and corner fit. If changing the clearance, update `SOCKET_CLEARANCE` and regenerate the full parts. V1's upright-printed coupon is not an equivalent test of the revised orientation.
2. Print the tray flat and both socket halves in their supplied orientations. A reasonable prototype starting point is PETG, a 0.4 mm nozzle, 0.20 mm layers, six perimeters, six top/bottom layers, and 40% infill. Use the calibrated profile for your actual PETG. The design targets printing without generated supports; inspect the short bridges before accepting that setting.
3. Slide an M4 nut into each of the four flange slots from the open mating side. Their flat sides align with the slot walls. Insert two M4 nuts in the rear half's outside hex pockets.
4. Place the halves around the bar, with the cap seated against the top stop and the round access openings aligned with the first rod hole. Join the lower ears with two M4 × 30 screws. Tighten only until the mating faces meet snugly; clean any interfering first-layer flare rather than forcing the halves closed.
5. Fasten the V2 tray with four M4 × 10 screws. Keep the cord notch toward the wall and the tray center 10 mm forward of the upright. Check that screw heads are recessed below the lamp seating surface.
6. Check the fit of the actual spool rod and its center screw through the access openings. A washer or shoulder larger than the reported 17 mm may need more clearance.
7. Evaluate the tray and socket before deciding on lamp retention. V2 deliberately has no hold-down, and its lip is not proof against a top-heavy lamp tipping.

The preview omits fasteners, lamp, and spool rod. The CAD checks include idealized screw and nut envelopes but do not establish physical tolerances or load capacity. Inspect PETG screw joints after initial use for loosening or creep.

## Verification

The three main parts and four fit-test variants each passed: valid single-solid CAD; watertight, consistently wound, connected STL; positive volume; and correct bed placement. The STEP assembly reimports as three valid solids. Checks cover collisions between parts, the idealized lamp base, a 20.49 mm square bar, a 17 mm spool rod, and nominal M4 screws and nuts. No strength simulation or physical load test was performed.

A local command-line slicing check was attempted with installed Snapmaker Orca 01.10.01.50, isolated temporary settings, the bundled U1 0.4 mm profile, and generic PETG. The process exited with code 139 before completing. Therefore no successful slicing or support-free toolpath result is claimed, and no printer-ready G-code is supplied.

## Regeneration

On the user's Mac, from this folder:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python build_model.py
```

Change dimensions near the top of `build_model.py`. Regeneration overwrites this folder's generated STLs, STEP, images, and validation report. The preview renderer uses macOS Helvetica; change its font path when running elsewhere.
