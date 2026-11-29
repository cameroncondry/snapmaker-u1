# Tote Topper 210 · Revision 09

Print the lower joint coupons first. Revision 09 uses an 80 × 80 mm foot, a 180 mm side-printed post and a removable detent pin. The bearing shoulders carry the tote. The pin retains the foot when the assembly is lifted. The rim sits 210 mm above the table. The [existing plate](01-corner-fit-saddle.3mf) matches the successful plate STL and 3MF byte for byte.

[Assembled view](assembly.png) · [Exploded lower joint](base-joint.png) · [Five-part assembly STEP](tote-topper-210-assembly.step)

## Print queue

1. Print the [lower post coupon](05-lower-post-coupon.3mf), [peg coupon](06-foot-peg-coupon.3mf) and [flat pin](03-detent-pin.3mf) in the production PETG. The wide opening is the pin entrance. Align the two bores before inserting the pin. Both collinear foot orientations work. Check that the post bears on the shoulder, the pin head seats flush and the joint releases from the entrance side. Use a small flat blade in the side recess to lift the head, then pull. Check the tips and head wings after repeated cycles.
2. Print the [upper post coupon](07-upper-post-coupon.3mf) and [plate locator](04-plate-locator.3mf). With the nominal equal widths, either end of the locator can go into the post. If you adjust the ends independently, the 15 mm section goes into the post. Seat one printed plate and check rocking and removal. Record which machine made each part.
3. Try real box cardboard in both 3.50 × 6.00 mm slots on the lower coupon. The mouth opens to 4.30 mm. A 3.4 mm panel can reach at least 5.6 mm before encountering the floor corner breaks. Install the pin before the panels. Slide a panel out if it obstructs the extraction recess.
4. Print [one full foot](02-foot.3mf) and one full leg. Open the [Mini diagonal leg](01B-post-mini-diagonal.3mf) or the [U1 side-print leg](01-post-side.3mf). Both grooves face up. Keep one leg per Mini plate. Check for bow after cooling, verify the sole sits flat and try the complete corner with the tote.
5. After the first corner fits, print the remaining three sets. Fit all four under the empty tote and check rocking, slip and clearance at full bed travel and toolhead height. Slide in the cardboard after positioning the supports. Actual four-leg stability, cardboard variation and repeated release are physical checks.

For Mini coupons 05 and 07, turn the supplied side-lying part 45° **in the plane of the bed** and center it. The separate Mini production file already has this rotation. The dry slices used a 5 mm outer brim on the side-lying parts and zero skirt loops. Check placement with your usual skirt. Keep all coupon and full-part process settings matched. Foot and locator print upright and pin prints flat. These 3MFs contain geometry only.

## Dimensions that determine fit

Edit the defaults in [design.py](design.py) and regenerate the exports and their matching coupons. All listed side gaps are **per face**. A change from 0.10 to 0.15 mm reduces a centered male part's overall width by 0.10 mm. Specify which joint felt loose or tight. The actual effect of the provisional 0.10 mm is awaiting the cooled test print.

| Control | Current geometry | Surfaces affected and matching print |
|---|---|---|
| `Fit.lower` | 24.30 mm foot peg inside a 24.50 mm square post opening | Changes the four controlling peg faces. The 45° peg corner faces also offset along their normals and have extra room in the square socket. Reprint foot or coupon 06. |
| `Fit.upper_post` | 24.30 mm lower locator section inside 24.50 mm square upper socket | Adjusts the locator's four working flats and relieved corners along its lower 15 mm. Reprint locator 04. |
| `Fit.plate` | 24.30 mm upper locator section inside the printed 24.50 mm plate aperture | Adjusts all four straight and four 45° locator faces. The plate itself is the dimensional reference. Reprint locator 04. |
| `Fit.pin` | 4.80 mm square shaft in a 5.10 mm passage, 0.15 mm each side | Changes the shaft guide in the foot and post and the thickness clearance in both end recesses. Reprint foot/post or coupons 05 and 06. |
| `Fit.head` | 8.80 mm head in a 9.20 mm wide pocket, 0.20 mm each side | Changes the width across the head wings in the post. The lateral extraction notch relieves part of one wing. Reprint post or coupon 05. |
| `Fit.pocket` | 6.00 mm free barb width, relieved passage 6.60 mm wide, 0.30 mm each side | Changes the lateral relief for the detent in the peg and housing. Keep distinct from shaft clearance, finger travel and the stop. Reprint lower pair or coupons 05 and 06. |
| Axial seating | 24.0 mm lower engagement, 24.5 mm socket depth, 0.50 mm floor relief | The foot bears on its shoulder. The upper locator bottoms in its 15 mm post socket and stands 4.50 mm into the plate, recessed 0.50 mm from the rim plane. |
| Pin position | Flush head, 0.30 mm tip recess | Measured along the pin axis from the octagonal flats. Shoulder contact defines full insertion. The fingers sit in their free shape when seated. |

The 40.50 mm octagon has a 16.78 mm bed facet before the pin opening and end bevels. Its 11.86 mm corner cuts leave a nominal 2.00 mm ligament between each slot floor and the post socket's straight wall. The 3.60 mm sole carries a 54 mm octagonal pyramid that meets the leg on matching 39.70 mm end flats. The post carries the plate at 205 mm. Both slots have 0.40 mm lead-ins. The two ridges adjoining the printing facet rise directly at 45°. The other six ridges have 0.35 mm edge breaks. The spring slit has a rounded termination. Square socket working faces and axial seating lands establish the fit.

![Cross-section of the fully seated pin](pin-section.png)

## Checked results

- **Fit and travel passed in CAD.** All ten pairs in the five-body assembly are free of intersecting material. The measured bearing footprints are approximately 627 mm² at the foot and 619 mm² at the plate. A second build used different values for all six clearances and passed independent surface probes. A deliberately oversized peg section produced interference in a digital test. The pin sits relaxed at full insertion and after 0.30 mm of withdrawal. By 0.50 mm the withdrawal ramp engages. A bent-finger envelope clears the insertion path in both directions; actual operating force and fatigue life require the printed pair.
- **Geometry and orientation passed.** The eight new STL/3MF pairs, including the Mini's alternate leg orientation, describe single watertight solids in their bed orientations. The STEP reimports as five valid components with matching total volume. All four functional parts passed the 1.5 mm sampled wall and 45° downward-overhang screens. The closest measurements were 1.53 mm around the post's pin passage and 1.56 mm at a pin head wing.
- **Slicing passed on both printers.** Seven jobs per printer reached full height with supports off. The comparison uses OrcaSlicer 2.5.0-dev, Snapmaker U1 0.4 mm at 0.20 mm layers, and Bambu Studio 02.09.01.70, A1 Mini 0.2 mm at 0.12 mm layers with the saved black PETG HF filament overrides. Both use 15% infill. The U1 benchmark has two wall paths (about 0.87 mm), 1.0 mm top and 0.6 mm bottom. The Mini benchmark has four wall paths (about 0.88 mm), 0.84 mm top and 0.60 mm bottom. For your production profile, the established structural starting target is about 1.6 mm of walls and 1.0 mm of skins. Slice your coupon with the shells you intend to use for the leg.
- **Material and bed space.** One complete lower assembly and locator, excluding the printed plate, is about 107 g on the U1 and 104 g on the Mini. The revision 08 comparison was 153 g and 148 g respectively. The diagonal Mini leg's brim centerlines span approximately 16.1 to 163.9 mm on both axes. Bambu labels a 178.34 mm leg move as a bridge. It crosses 71 roads on the preceding layer, with at most 2.59 mm between crossings or ends. This spot check does not measure PETG sag.

## Verify or rebuild

From the repo root, use the existing [pinned CAD setup](../skill-tests/setup.sh) for the generator and native wall/overhang inspector. The geometry build itself uses [these pinned requirements](../revision-08/requirements.txt). The dry-slice script uses the installed Bambu Studio and OrcaSlicer application profiles on macOS. It writes temporary process copies and G-code under the ignored `.tmp/` directory.

```sh
# Prepare the two pinned CAD environments.
bash models/tote-topper-210/skill-tests/setup.sh

# Generate the geometry, verify the assembly and inspect the printable solids.
export PYTHONDONTWRITEBYTECODE=1
r09=models/tote-topper-210/revision-09
.tmp/skill-trials/cq/bin/python "$r09/build.py"
.tmp/skill-trials/cq/bin/python "$r09/check.py"
.tmp/skill-trials/khana-env/bin/python "$r09/inspect_fdm.py"

# Render the installed pin section and dry slice each part for both machines.
MPLCONFIGDIR="$PWD/.tmp/r09/mpl" .tmp/skill-trials/cq/bin/python "$r09/pin_section.py"
.tmp/skill-trials/cq/bin/python "$r09/slice_check.py"
```

[Assembly checks](assembly-checks.json) · [Mesh measurements](meshes.json) · [Orientation-aware thickness and overhang screen](fdm-screen.json) · [Per-part dry slices](slices.json)
