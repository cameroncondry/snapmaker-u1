# U1 light perch — V3

V3 matches the user's confirmed socket-head screws and standard M4 nuts. V2 already used available lengths, so screw sizing stays M4 × 10 and M4 × 30. This revision improves assembly and identification without adding any lamp restraint. The original tray lip remains.

## Hardware to take from your kit

| Quantity | Hardware | Location |
|---|---|---|
| 4 | M4 × 10 mm socket-head cap screws | Tray to socket flange |
| 2 | M4 × 30 mm socket-head cap screws | Join the two lower socket halves |
| 6 | Standard M4 hex nuts | Four flange slots, two rear outside pockets |

Your available screw lengths, recorded for future revisions: M3: 10, 14, 20 mm; M4: 10, 20, 30 mm; M5 and M6: 10, 20, 30, 40 mm. The model does not require M3, M5, or M6 screws, heat-set inserts, or printed threads.

Dimensions assume nominal M4 socket heads 7 mm diameter × 4 mm tall and nuts 7 mm across flats × 3.2 mm thick. Holes are 4.5 mm nominal clearance; round head recesses are 8.4 mm diameter × 4.2 mm deep. Nut pockets/slots allow 7.3 mm across flats. The socket's horizontal-axis tray-screw holes include a small roof relief. Screw length is measured under the head. The user confirmed socket-head screws and M4 nuts; test the actual pieces before printing the full model.

## New quality-of-life details

- Recessed `M4x10` and `M4x30` labels identify the screw locations on both socket halves. `FRONT V3` / `REAR V3` identify the parts. The tray underside identifies its front and screw size. Labels remove about 0.44 mm of material and do not protrude into the bar/lamp fits or the print bed.
- Two shallow, chamfered locating keys on the front half align with pockets in the rear half. One pocket is longer along the line between the keys to allow for printing variation. These guide assembly; the screws provide the clamping force. Do not force them together.
- Bar-fit coupons have their actual bore dimension engraved underneath, so the three sizes remain distinguishable after printing.
- A separate M4 hardware-fit block checks the head recess, hex pocket, and side-loaded nut slot using an M4 × 10 screw. It tests clearances, not joint strength.
- V2's chamfers, lead-ins, rounded lug roots, accessible nut slots, cord notch, and side-print orientations remain.

## Files

| File | Use |
|---|---|
| `tray.stl` | Print one, flat underside down |
| `socket_front_side_print.stl` | Print one as supplied; outside face down, channel and keys up |
| `socket_rear_side_print.stl` | Print one as supplied; outside face down, channel and key pockets up |
| `m4_hardware_fit_test.stl` | Print one before the full parts |
| `split_fit_20.99mm_print_2.stl` | Print two copies for the nominal bar-fit check |
| `split_fit_20.79mm_print_2.stl`, `split_fit_21.19mm_print_2.stl` | Alternate fit sizes |
| `lamp_fit_ring_134mm.stl` | Optional lamp-base diameter check |
| `light_perch_v3_assembly.step` | Three editable solids in assembled positions |
| `preview.png`, `print_orientation.png` | Assembly and print-orientation views |
| `build_model.py`, `render_preview.py`, `requirements.txt` | Adjustable source and renderer |
| `DESIGN_REVIEW.md` | Community suggestions, supporting guidance, and design decisions |
| `validation.json` | Geometry and nominal hardware-fit results |

Use both V3 socket halves together; V2's rear half has no key pockets. The tray's mounting pattern and dimensions match V2, so an already printed V2 tray remains mechanically compatible with the V3 socket.

## Fit tests and assembly

1. Print the M4 test block. The station with a bottom hex pocket checks the screw-head and hex-pocket fits; the station with the side slot checks nut insertion and anti-rotation. Use an M4 × 10 screw. Its tip will protrude under the test block; do not tighten it against the table or treat it as a strength test.
2. Print two 20.99 mm split coupons and hold their mating faces together around the capped bar without force. Their labeled outer faces point away from the bar. If another size fits better, change `SOCKET_CLEARANCE` and regenerate the full socket before printing it. These short coupons do not test the entire 60 mm engagement or the locating keys.
3. Print the main parts in the supplied orientations. Starting settings: PETG, 0.4 mm nozzle, 0.20 mm layers, six perimeters, six top/bottom layers, 40% infill, and the calibrated profile for your filament. The design targets no generated supports; inspect the short hardware bridges and the recessed text in your slicer. Text on bed-facing surfaces is formed in the first few layers.
4. Insert four M4 nuts through the flange slots before closing the halves. Insert the other two nuts in the rear outside hex pockets.
5. Seat the halves around the upright and align the two shallow keys. The cap meets the upper stop, and the first rod opening aligns with the bar hole. The halves should meet without the keys bottoming out or forcing the channel around the bar.
6. Fit two M4 × 30 screws through the lower ears. Tighten snugly, then attach the tray with four M4 × 10 screws. The underside `FRONT` label points toward the room, and the cord notch points toward the wall. Confirm the screw heads sit below the lamp seating surface.
7. Check the actual spool rod and center screw through the access openings. Evaluate the perch before deciding on lamp retention; V3 deliberately has no hold-down.

## Dimensions and limits

Tray: 134 mm inside / 140 mm outside diameter, 6 mm floor, 14 mm lip, 10 mm forward offset. Bar reference: 20.49 mm square including cap; assembled bore: 20.99 mm; engagement: 60 mm. Tray screw pattern: 42 × 17 mm. Spool-rod opening: 22 mm around the reported 17 mm rod, centered 22.5 mm below the cap. Main exposed edges retain 0.6 mm chamfers and smaller opening lead-ins.

Socket halves print within 60 × 66 mm footprints. Front height is 18.4 mm including the 1.4 mm projecting keys; rear height is 17 mm. Each key is nominally 2.4 × 4 mm in the mating plane. The first pocket is 2.9 × 4.5 mm, the second 4.0 × 4.5 mm; both are 1.9 mm deep with entry chamfers.

Using bar-center reference distances, the reported wall/cover spacing leaves about 10 mm behind the tray and 30 mm toward the cover. Verify at the installed height. Official-cover compatibility, physical fit, print quality, and load capacity remain unverified. PETG joints may need inspection after initial use. Geometry checks include the bar, rod, idealized lamp base, printed parts, and nominal screws/nuts. All exported meshes are checked for watertightness and connectivity. The STEP reimports as three valid solids.

No printer settings were installed or changed. The V2 command-line slicing attempt crashed; V3 has not been successfully sliced or physically tested. No printer-ready G-code is supplied.

## Regeneration

On the user's Mac, from this folder:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python build_model.py
```

Adjust dimensions at the top of `build_model.py`. Generation overwrites this folder's STLs, STEP, preview images, and validation report. The source verifies that selected screw lengths occur in the supplied inventory. The renderer uses macOS Helvetica; CAD label text uses Arial.
