# Tote Topper 210 | skill tests

**Try the reversible pin first.** It costs less than 1 g and works with a revision 08 post and foot. If a corner already feels rigid and the original pin is easy to reach, the lighter foot offers the clearest measurable improvement. The deeper guide is worth testing if a seated leg still rocks.

![Sections through the three actual designs](sections.png)

Each folder contains a complete one-corner kit, printable meshes, a CAD assembly, assembly and joint previews, and checks. The STL and 3MF of the printed plate match [revision 08](../revision-08/) byte for byte. All variants retain the 210 mm rim height, the 110 mm foot span, the 180 mm side-printed leg and both 3.5 × 6 mm cardboard slots. The nominal peg-to-socket clearance is 0.10 mm per flat face. Each trial changes a specific part so an observed difference has a useful control.

## Which one to try

| Trial and first print | What changed | Physical question |
|---|---|---|
| [01 · TrillyD13 foot](01-trilly/03B-base-upright.3mf) | The outer flange drops from 7 to 3.6 mm. A short 45° transition meets the full-height pedestal. It keeps the r08 sole, bottom edge break and mating geometry, with a 0.45 mm edge break around the new flange. | Does the thinner rim sit flat after cooling and resist rocking under the empty tote? Use an existing post and pin. |
| [02 · Flowful detent pin](02-flowful/03C-lock-pin.3mf) | A flat-printed, split PETG tip replaces the loose filament keeper. The ramp on either side of the detent lets the same handle insert and withdraw the pin. | Can you seat it and pull it back out from the accessible side? Test repeated insertion, tip whitening, and retention under an ordinary tug. Keep the r08 pin handy. |
| [03 · CAD Khana lower post coupon](03-khana/02B-lower-post-and-card-coupon-side.3mf) and [matching peg coupon](03-khana/02C-base-peg-coupon-upright.3mf) | The peg engages 24 mm instead of 15 mm. Its socket is 24.5 mm deep. The load remains on the same shoulder, and the original cross-pin and keeper still fit. | Does the longer guide reduce rocking enough to justify its longer insertion travel? Test the matched pair with the original pin. A deep foot needs the deep post. |

## Single-corner dry slices

One post, foot, pin and locator, each sliced separately. Totals exclude the already-printed plate and the coupons. Time is the sum of the slicers' estimates rounded to the nearest minute. Compare variants within a printer. The stock production processes chosen here use different shells.

| Complete corner | U1 PETG, 0.4 mm | Mini PETG HF, 0.2 mm |
|---|---:|---:|
| Revision 08 control | 152.70 g · 5 h 01 min | 148.37 g · 15 h 49 min |
| TrillyD13 | 147.75 g · 4 h 53 min | 143.30 g · 15 h 21 min |
| Flowful | 152.68 g · 5 h 01 min | 148.36 g · 15 h 49 min |
| CAD Khana | 154.52 g · 5 h 08 min | 149.91 g · 16 h 00 min |

The final foot saves 4.95 g and about 8 minutes on the U1, or 5.07 g and 27 minutes on the Mini. An initial shallow taper saved only 0.91 g on the U1 and added about 44 minutes to the foot. Replacing the long terraced surface made a larger difference than removing material alone. Four final feet save about 20 g.

For the Mini, open the supplied **mini-diagonal-post.stl** in the chosen folder to start with the actual verified bed orientation. The complete leg takes about 10 h 04 min by itself in this comparison. The user also reports successful edge-to-edge placement. Use one leg per plate and the established PETG profile for physical testing. Keep shell thickness consistent between a coupon and its matching full part. Revision 08's functional target is about 1.6 mm of wall and 1.0 mm of top/bottom skin; reslice to get costs for that setup. [Revision 08 print notes](../revision-08/README.md)

## What each skill contributed

- **TrillyD13** supplied the protected-interface workflow, single-part build123d approach, capability preflight and mesh measurement. Its default machine is the H2C. Its preflight did not recognize the isolated build123d environment. We verified the actual kernels and both installed slicer profiles directly. Its own instructions delegate multi-part checks to CAD Khana, which passed 11 checks on the revised foot assembly. [Pinned skill](https://github.com/TrillyD13/3d-printing-skill/blob/54e837a8f372833962bdb68e543756d14c85b320/SKILL.md) · [Foot mesh check](01-trilly/mesh-check.json) · [Joint check](01-trilly/assembly-check.json)
- **Flowful** supplied the CadQuery design and iteration workflow and its actual mating checker. We ran the checker on both locators for collision and lateral capture. A separate insertion sweep found intentional interference only during tip entry/release: at rest the pin clears, and a 4.08 mm compressed tip envelope passes the 4.2 mm bore. Each side of the 5.16 mm detent needs about 0.48 mm deflection to pass the nominal opening. Hand force, PETG springback and cycle life need a physical pin. [Pinned skill](https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/SKILL.md) · [Fit checks](02-flowful/checks.json)
- **CAD Khana** supplied build123d assembly assertions, an interference control and orientation-aware FDM checks. All 12 nominal assembly assertions passed. Widening a band of the peg to 25 mm produced exactly the expected post/base failure at 22 mm³ of overlap. For the same nominal clearance, the longer guide reduces the calculated clearance-only angular allowance from roughly 0.76° to 0.48°. Shoulder contact, compliance, shrinkage and the pin affect the actual result. Both parts passed the 45° overhang check. Both failed the 1.5 mm wall check near the cross-pin exits: 1.05 mm on the post and 0.50 mm on the peg. The baseline gives the same readings at symmetry-related points. Inspect the bore lips after insertion and pulling. [Pinned skill](https://github.com/cyberchitta/cad-khana/blob/99ef3863e92b7c167e43e65f3026e2dd4aac3374/skills/cad-khana/SKILL.md) · [Nominal assertions](03-khana/mechanism.json) · [Failed control](03-khana/oversized-control.json) · [Post](03-khana/deeper-post-fdm.json) · [Foot](03-khana/deeper-base-fdm.json)

## Printer validation and calibration

- **Geometry passed.** New meshes are single, watertight solids, start at Z0 in print orientation, and agree with their 3MF exports. The five-body assembly STEP files reimport with matching envelope and volume. Checks probe seating and lateral contact, positive capture of the post by the pin, axial insertion, both card slots and the preserved plate. Calculated bearing areas are about 1,109 mm² on the base and 1,067 mm² under the plate.
- **Both offline slicers completed.** OrcaSlicer 2.5.0-dev used the bundled U1 0.20 Quality process, Snapmaker PETG, High Temp Plate, two walls and 15% infill. Bambu Studio 02.09.01.70 used A1 Mini 0.2, 0.12 Draft, four walls and 15% infill with the saved black PETG HF filament overrides (250 °C, 75 °C textured plate, 4 mm³/s, 0.94 flow). These are reproducible comparisons. Choose your usual production process in the slicer. Full data include the shared printed plate and coupons. [Per-part slice results](slices.json)
- **Placement passed.** Side-printed parts use a 5 mm outer brim. The comparison uses zero skirt loops. Both Mini post slices reached 50.26 mm for a 50.20 mm-tall mesh. Their diagonal brim centrelines run from 16.12 to 163.88 mm on both bed axes. The dry-slice tool pre-rotates and centres the actual mesh because Bambu Studio's CLI rotation produced a half-height result and automatic arrangement could turn it edge-to-edge. It checks emitted height and the brim footprint. Your skirt can change those bounds.
- **Support-off slicing passed.** No support extrusion sections appeared. U1 external bridge moves on the changed full parts were at most 2.30 mm. Bambu also uses its Bridge tag over internal infill. Its longest leg move with that tag was 178.34 mm. At Z32.02 mm the line crossed 70 straight extrusion paths in the previous layer, with at most 2.59 mm between crossings or endpoints. This is a spot check on the longest labelled move. Actual sag, strength, warping and full-frame stability need physical prints.
- **Calibration is application-specific.** None of the skills calibrated a live machine. For the Mini and U1, print a mating pair in production orientation with each current PETG profile and label which machine made each piece. Check same-printer pairs first, then swap the posts and pegs if cross-printer interchangeability matters. Measure the flats away from the first-layer flare and pin bore. The modeled peg/socket are 24.30/24.50 mm. A tight pair from one machine and a loose pair from the other are different observations. Record cooled peg width, socket width, shoulder seating, lateral rock and insertion/removal separately before changing a profile.

## Rolling print queue

1. Continue the revision 08 leg already in your queue, one per plate.
2. Print the Flowful pin on the U1, about 5 minutes and 0.95 g. Try it in your existing lower joint.
3. If base play remains, print CAD Khana's two lower coupons on the U1, about 80 minutes and 30.97 g combined. Compare with revision 08 using the same pin and cardboard.
4. When another foot is needed, print one TrillyD13 foot and check it on a flat table with the existing post and empty tote.
5. Take the most promising combination through a single full corner. Check full printer travel, lateral stability and panel insertion before making a set.

## Reproducing the tests

Use the Snapmaker repo root. The scripts read their inputs from the ignored `.tmp/skill-trials` directory. The two kernels use separate environments because they rely on different OpenCascade versions. The public source archives and dependencies are pinned below; only the isolated CAD Khana checkout needs its upstream lockfile. The Mini comparison also uses the existing sibling calibration archive named in [dry_slice.py](dry_slice.py). The two installed desktop slicers provide the machine profiles.

```sh
# Set up the experiment from the Snapmaker repository root.
bash models/tote-topper-210/skill-tests/setup.sh

# Build the geometry, run both native control cases and dry-slice the exported parts.
bash models/tote-topper-210/skill-tests/rebuild.sh
```

The fixed source and successful physical plate stay in [revision 08](../revision-08/). Test variants can be evaluated independently. Choose a production revision after the physical results are in.
