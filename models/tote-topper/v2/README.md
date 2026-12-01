# Tote Topper V2

Start with the two cardboard gauges on the Mini. Choose one board family, one foot and one hardware fit for a single corner. The [design dimensions](../../../DESIGN.md), [assembled view](assembly.png) and [socket section](socket-section.png) show how the parts fit together. Physical validation is pending.

## Parts by build

| Per corner | Print files (geometry-only 3MF) | Choice |
| --- | --- | --- |
| 1 plate | [Pinned plate](common/plate.3mf) | Same for both panel widths and fits. |
| 1 foot | [Vent](common/foot-vent.3mf), [Amazon low](amazon/foot-low-amazon.3mf), [spool-box low](spool/foot-low-spool.3mf) | Vent leaves 25.2 mm below either panel. Low leaves 3.6 mm and matches the selected leg. |
| 1 leg | U1 [Amazon](amazon/leg-amazon.3mf) or [spool box](spool/leg-spool.3mf). Mini [Amazon diagonal](amazon/leg-amazon-mini.3mf) or [spool-box diagonal](spool/leg-spool-mini.3mf). | Side-print on the supplied bed face. The Mini files have the same geometry at a 45° bed angle. Use one at a time. |
| 2 keys, 4 pins | [Snug key](snug/key-snug.3mf) and [pin](snug/pin-snug.3mf), or [Loose key](loose/key-loose.3mf) and [pin](loose/pin-loose.3mf) | Start at Snug, 0.10 mm per side. Loose is 0.20 mm per side. Housings are common to both. V1 hardware is a different interface. |
| 1 shared tool | [Pin pusher](common/pin-pusher.3mf) | One per build. Insert the narrow end opposite the flush head. |

A complete frame uses 4 legs, 4 feet, 4 plates, 8 identical keys and 16 pins. Each print file has a matching STL. [Assembled STEP files](assemblies) include all eight family, foot and fit combinations.

## Rolling print queue

1. Print the two Snug comparison pins, one key and the pusher on the Mini. The narrow test pin has a 0.95 mm working slit. The reference pin uses 1.14 mm. Their exterior and central detent match.
2. Print both short joint coupons and the width gauges. Test the pins in the same coupon and key. Check that the prongs relax in their pocket and the pusher frees each pin. Then fit real 2.75 and 1.75 mm cardboard. The gauge notches mean nominal, +0.15 and +0.25 mm. The production grooves use +0.25.
3. Test the two failure sites on separate intact coupons. Pull the pinned joint axially. Bend a fitted cardboard edge outward on a fresh coupon. Inspect the socket lips, groove roots and visible layer seams. Record the first fracture location. Repeat the winning coupon on the U1 using the intended production spool.
4. Print one bare plate. Test every molded rim corner, installed key balance and hand access to the pin and pusher. Use the pusher with the tote lifted. Print one foot and one leg to complete the first corner. Check the chosen ventilation gap and a full sweep of the printer bed, cables and tubes.
5. After the first corner passes, print the remaining three. Stack bare plates in the same orientation. Check the assembled frame for rocking and racking when pushed gently from one leg.

## Digital checks

[Mesh dimensions](mesh-checks.json), [assembly and pin fits](fit-checks.json), [FDM wall and angle screen](fdm-screen.json), [nearby U1 toolpaths](layer-witnesses.json) and [slicer estimates](slices.json). The CAD verifies independent support on each side of the key, insertion and pusher approach, and stacking of two unpinned plates. The roof of the upright key includes a short intentional bridge, up to 3.14 mm between supports. Inspect it for PETG sag when testing both pin slits. The structure and the assembled tote still need physical testing.

Offline U1 estimates use the 0.4 mm Snapmaker PETG / 0.20 Quality preset (two walls, 15% infill). Mini estimates use 0.2 mm / 0.12 Draft with the saved PETG HF material overrides. Full legs use a 5 mm brim. Match shell and skin thickness, material and orientation for a nozzle comparison.

## Reproduce

From the U1 repository root, run the setup once, then generate the geometry, inspect fits, screen the delivered orientation and slice offline. The wall screen emits its report and a nonzero exit for the documented screen exceptions. The slice step requires the local desktop CLI profiles and sibling calibration file identified in [dry_slice.py](../tools/dry_slice.py).

```sh
# Set up the pinned CAD and inspection tools.
bash models/tote-topper/tools/setup.sh

# Regenerate geometry and all editable STEP assemblies.
.tmp/skill-trials/cq/bin/python models/tote-topper/v2/build.py

# Verify actual interfaces and fit, then inspect wall and overhang witnesses.
.tmp/skill-trials/cq/bin/python models/tote-topper/v2/verify.py
.tmp/skill-trials/khana-env/bin/python models/tote-topper/v2/screen.py

# Slice locally and inspect emitted extrusion paths.
python3 models/tote-topper/tools/slice_release.py models/tote-topper/v2
python3 models/tote-topper/v2/layers.py
```
