# Tote Topper 210 · Revision 10 production set

**Start with the 0.00 mm kit.** One corner uses one common leg, one common foot, your printed rim plate, one reversible top key, one removable bottom key and two identical pins. The 0.10 mm kit fits the same large parts. The two earlier banded locator samples are archived in the [fit-trial notes](../README.md#earlier-banded-fit-tests).

[Assembled corner](assembled.png) · [Exploded bottom key and two pins](lower-joint.png)

## Choose the parts

| Common part | Per corner | Print orientation |
|---|---:|---|
| [Mini leg, pre-rotated 45°](common/leg-mini-diagonal.3mf) **or** [U1 leg](common/leg-side.3mf) | 1 | Sideways, long flat down, both panel grooves up. The files are two orientations of one leg. |
| [Foot](common/foot.3mf) | 1 | Broad sole down. The replaceable key drops into the open socket. |
| [Rim plate](common/01-corner-fit-saddle.3mf) | 1 | Reuse a printed plate. STL and 3MF match revision 09 byte for byte. |
| [Lower leg coupon](common/lower-leg-coupon.3mf) | Optional test | Same bed face as the leg. Rotate 45° in the bed plane on the Mini for a production-matched test. |

| Fit per face | Top key · 1× | Bottom key · 1× | Pin · 2× | Assembly CAD |
|---|---|---|---|---|
| **0.00 mm · default** | [24.50 mm](fit-0p00/top-key-0p00.3mf) | [24.50 mm](fit-0p00/bottom-key-0p00.3mf) | [4.80 mm shaft](fit-0p00/pin-print-two-0p00.3mf) | [STEP](fit-0p00/tote-topper-0p00.step) |
| **0.10 mm · alternate** | [24.30 mm](fit-0p10/top-key-0p10.3mf) | [24.30 mm](fit-0p10/bottom-key-0p10.3mf) | [4.60 mm shaft](fit-0p10/pin-print-two-0p10.3mf) | [STEP](fit-0p10/tote-topper-0p10.step) |

The pin file contains **one** pin. Set quantity to two per corner. Print keys upright and pins flat as supplied. Each 3MF has an STL alongside it. For four corners with printed plates, the bill is four legs, four feet, four top keys, four bottom keys and eight pins.

## What determines the fit

- **Top key.** Uniform width over the 19.5 mm length, apart from matching 0.45 mm end chamfers. Either end can enter the post or the plate. It seats 15 mm in the post, projects 4.5 mm into the plate and clears the rim plane by 0.5 mm.
- **Bottom key.** A separate 43 mm insert with two cross-bores, uniform external flats and identical 0.5 mm end chamfers. It seats 19 mm into the foot against a registration floor. Another 24 mm enters the leg with 0.5 mm tip relief. The foot shoulder carries the leg. The two cross-pins retain the insert and leg when lifted.
- **Common sockets.** The leg and foot sockets accept the largest 24.50 mm key. They have a 5.10 mm straight pin guide. The controlling throat inside each bottom key is 4.80 mm. The default shaft therefore has 0.00 mm per face in the key and 0.15 mm in the housing; the alternate has 0.10 mm and 0.25 mm respectively. The spring tips have their own relieved pockets to relax when seated. The head sits flush and releases from the entrance side.
- **Dimensions.** The leg is 180 mm long and 40.5 mm across flats, with two 3.5 × 6 mm cardboard grooves. The Mini diagonal export occupies 155.35 × 155.35 mm. Centered on a nominal 180 mm square bed, the full envelope plus a 5 mm brim leaves about 7.3 mm per edge before your skirt. The foot is 80 × 80 × 25 mm. Its shortened taper gives the lower pin a flat accessible face. Rim seating height is 210 mm.
- **Compatibility.** Use the production leg and foot together. Their pin axes are 39 mm and 16 mm above the table. The earlier leg and integral-peg foot used a different lower joint.

## Print and assemble one corner

1. Print one foot, a default bottom key, two default pins and the lower leg coupon. Use the same PETG, shells and orientation intended for the full leg. The pin uses a smaller, horizontal interface than the measured plate keys. Its operating force is still untested.
2. Align the bottom key's cross-bores with the foot entrance before dropping it onto its floor. Either end can go down. A quarter-turn puts the holes on the wrong diagonal. Insert the first pin head-last until flush.
3. Orient the coupon's cardboard grooves toward the future panels. Slide it onto the key, seat the shoulder, and insert the second pin. Try a gentle pull, then lift each head from its side notch with a small flat blade. Check the fingers for whitening or damage. Use finger pressure on the matched alternate set if the default binds.
4. Print one full leg and one top key. Put the locator into the top socket either way and seat the printed plate. Repeat the edge-push test. Install the pins before adding cardboard so their heads are accessible.
5. If the cooled corner sits square and releases deliberately, make the other three. Check the empty tote for rocking and printer travel at full bed and toolhead extension before fitting the panels.

## Measurements and verification

The larger banded test measured **24.32 × 24.19 mm**, the smaller **24.27 × 24.15 mm**. On the short working bands the CAD widths were 24.50 and 24.40 mm. On the long bodies both were 24.30 mm. If measured on the working bands, the larger part was 0.18 and 0.31 mm undersize and the smaller 0.13 and 0.25 mm undersize. The observed width differences are 0.05 and 0.04 mm. Measurements depend on jaw height, axis and the printed socket. To diagnose the residual play, measure across opposing straight flats, above the bottom flare and below the end chamfer, then measure the plate opening on the corresponding axes. The fit choice is empirical; no global scale factor was applied.

The [CAD checks](fit-checks.json) measure the actual interfaces, seating, anti-lift capture, relaxed and compressed pin positions, reversed keys and seven-body assemblies. The [mesh checks](mesh-checks.json) and package reimport check the print files. The [PETG screen](fdm-screen.json) checks the common leg, foot and all six fit parts at a 1.5 mm sampled wall minimum and 45° downward overhang limit. These are geometry checks. In your own slice, inspect the bore roofs, outer walls around each throat, bed footprint including skirt or brim, and support preview. Physical release force, cycle life and four-corner stability await testing.

## Rebuild

From the repo root, use the [pinned environment setup](../../skill-tests/setup.sh). Source dimensions are in [model.py](model.py). The fit variants are defined in `FITS`. The generated 3MFs contain geometry only.

```sh
# Build the printable parts, mesh packages, assemblies and previews.
export PYTHONDONTWRITEBYTECODE=1
p=models/tote-topper-210/revision-10/production
.tmp/skill-trials/cq/bin/python "$p/build.py"

# Check the assemblies and printable packages, then screen the print-oriented solids.
.tmp/skill-trials/cq/bin/python "$p/check.py"
.tmp/skill-trials/khana-env/bin/python "$p/screen.py"
```
