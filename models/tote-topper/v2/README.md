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

1. **Mini, black PETG HF.** Print the [2.75 mm Amazon gauge](amazon/gauge-amazon.3mf) and [1.75 mm spool-box gauge](spool/gauge-spool.3mf). Try an actual cut edge of each stock. One notch is nominal, two are +0.15 mm, three are +0.25 mm. The legs currently use the three-notch width. If only a narrower slot suits the stock, change the width in `geometry.py` and regenerate its family before printing a leg.
2. **Mini, short joint.** Print the [Amazon coupon](amazon/coupon-amazon.3mf) and [spool-box coupon](spool/coupon-spool.3mf) on their supplied broad bed face, rotated 45° in XY on the Mini to match its leg. Each is the actual first 30 mm of the leg. Add one Snug key, two Snug pins and the pusher. Join the coupons end to end with the key. Test cardboard insertion in the production orientation and cycle the pins. Pull the pinned joint by hand and inspect both guide lips, then use the pusher to separate the samples. Keep one intact coupon for bending the cardboard guides outward with the board fitted. Use the other for a destructive pin-retention test with an undamaged mating piece. If a sample cracks early, print a replacement before testing the second failure mode. Record where each fracture starts. Switch to Loose if the key requires prying.
3. **U1, actual production spools.** Repeat the short joint using the leg and key materials you intend to use, plus both hardware fits if needed. Keep the pin and key paired. Color or printer changes can change fit. Recheck release after the parts cool and after repeated insertion. Use the remaining black for coupons or hidden keys. Orange legs with green feet and plates and black pins are the proposed colorway, subject to available spool mass.
4. **One complete corner.** Print one foot, plate, leg and two matched keys/four pins. Seat the lower key into the foot, pin it, slide the leg onto the shoulder and pin the leg. Pin the upper key to the plate first and set it on a level table to check balance. Fit it to the leg and insert the fourth pin. Check both ends of the leg, both panel directions and assembled pin removal. Pin and release the upper connection with the tote lifted for access.
5. **All four actual tote corners.** Move that first corner to each position. Inspect the molded radius, boss clearance, rim attachment, wobble and pin access. Check full machine travel, draft gap and rocking from corner lift. A single corner cannot establish whole-frame racking resistance.
6. **Remaining three.** After one complete corner passes, print the remaining matched sets, one leg per job. Check the frame on a flat table. Gently push one leg and observe whether the other corners follow without detaching or twisting. Record that result before publishing.

## Digital review

The U1 reference slice estimates **129.81 g per corner** with the Amazon leg, vent foot and Snug hardware, or **519.24 g for four** plus 1.17 g for the shared pusher. The spool-box version is 129.04 g per corner. V1 at 0.10 measured 139.40 g per corner in its reference slices. For the Amazon V2 colorway, budget about 270 g orange for four legs and 220 g green for the four plates and vent feet, plus a reserve for tests and purge. The Mini slice estimates 3.72 g for both width gauges together and 25.16 g for both destructive coupons together.

- [Fit checks](fit-checks.json) cover actual CAD interference, reversibility, panel floor/top planes, pin travel, release approach, flat seating and a continuous 7.35 mm material envelope behind each groove. A uniform-density model gives 5.61–5.71 mm of balance margin with the plate on its pinned key. Real infill changes mass distribution.
- [Export checks](mesh-checks.json) cover the 17 neutral print meshes. Each has one connected solid at Z0. Eight nine-part STEPs were reimported and compared. Each Mini leg fits diagonally with a 5 mm brim.
- [FDM screen](fdm-screen.json) uses 1.5 mm minimum wall and 45° maximum overhang. All unique parts passed the overhang screen. The thin-wall screen flags local details in both legs/coupons, the feet, keys and plate. The leg/coupon has a roughly 1.23 mm wedge at the pin-head guide roof, and the vent foot a 1.29 mm wedge at its guide. These are distinct from the wall behind the cardboard. The other minima are the flared foot meeting the open low track (0.84 mm), the key bore meeting its end lead-in (1.48–1.50 mm) and the plate's diagonal edge beside the panel clearance (0.24 mm). These narrow tips and lips need inspection on the first articles. The pin itself passed at 1.50 mm.
- [Layer witnesses](layer-witnesses.json) give nearest positive-extrusion toolpath distances in mm around the sampled points on two adjacent U1 layers. [Offline slices](slices.json) record filament and feature types. Wall toolpaths are present near the sampled lips. The 7.35 mm envelope includes slicer infill. Neither result measures layer adhesion or breaking load.
- U1 estimates use the installed 0.4 mm Snapmaker PETG / 0.20 Quality preset, 15% infill, two wall loops at 0.42/0.45 mm, five top and three bottom layers (about 1.0/0.6 mm). Mini estimates use 0.2 mm, 0.12 Draft and the saved PETG HF filament overrides. Supports are off. Legs include a 5 mm brim. For a nozzle comparison match physical shell and skin thickness, material, orientation and load direction. The review starting targets are 1.6 mm shell and 1.0 mm skins; the reference U1 slice uses thinner sides and bottom. Use the production profile for the coupons and final weight estimate.

## Reproduce

From the U1 repository root, run the setup once, then generate the geometry, inspect fits, screen the delivered orientation and slice offline. The wall screen emits its report and a nonzero exit for the documented thin-edge findings. The slice step requires the local desktop CLI profiles and sibling calibration file identified in [dry_slice.py](../tools/dry_slice.py).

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
