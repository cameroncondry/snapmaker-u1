# Tote Topper 210 · Revision 11 production set

**First print:** one [foot](common/foot.3mf), one [0.00 bottom key](fit-0p00/bottom-key-0p00.3mf) and one [0.00 pin](fit-0p00/pin-0p00.3mf). These three files are byte-for-byte matches to revision 10. You can reuse any of them that you have already printed.

The new upper pin passes through the **leg and top key**. The top key stays with the leg when the plate lifts off. The key still enters the plate 4.5 mm, with the same flats and 0.45 mm end chamfers as [revision 10](../revision-10/production/README.md). The pin axis is 8.5 mm below the leg shoulder. The key now seats 21.5 mm inside the leg. Either end can go down. Align the cross-hole with the entrance in the leg. Two local flats give the pin bore a clean exit, with 45° transitions back into the key.

[Exploded upper joint](upper-joint.png) · [Assembled corner](assembled.png) · [Exploded lower joint](lower-joint.png)

## Print files

| Common part | Quantity per corner | Bed placement |
|---|---:|---|
| [Foot](common/foot.3mf) | 1 | Broad sole down |
| [Mini leg](common/leg-mini-diagonal.3mf) **or** [U1 leg](common/leg-side.3mf) | 1 | Same 180 mm leg. Long flat down, panel grooves up. Mini version is rotated 45° in XY. |
| [Plate](common/01-corner-fit-saddle.3mf) | 1 | Reuse your printed plate |
| [Lower coupon](common/lower-leg-coupon.3mf) and [upper coupon](common/upper-leg-coupon.3mf) | 1 each for testing | Same bed face as the full leg. Rotate 45° in XY on the Mini to match the diagonal leg. |

| Kit | Top key · 1 | Bottom key · 1 | Identical pin · 3 | Assembled CAD |
|---|---|---|---|---|
| **0.00 mm per face** | [24.50 mm](fit-0p00/top-key-0p00.3mf) | [24.50 mm](fit-0p00/bottom-key-0p00.3mf) | [4.80 mm shaft](fit-0p00/pin-0p00.3mf) | [STEP](fit-0p00/tote-topper-0p00.step) |
| **0.10 mm per face** | [24.30 mm](fit-0p10/top-key-0p10.3mf) | [24.30 mm](fit-0p10/bottom-key-0p10.3mf) | [4.60 mm shaft](fit-0p10/pin-0p10.3mf) | [STEP](fit-0p10/tote-topper-0p10.step) |

Each pin file contains **one** pin. For one complete corner use one at the foot and one at each end of the leg. For four corners with plates already printed, print four legs, four feet, four top keys, four bottom keys and twelve pins. Each printable 3MF has a corresponding STL. Use the revision 11 leg and top key together.

## Why the lower octagon fits

The square socket is 24.50 mm across. The bottom key's four opposing straight flats locate it front to back and side to side. The four clipped corners leave space in the socket corners. The foot shoulder carries the leg's weight. The lower key bridges the joint, and its two pins resist lift. Both housings have 5.10 mm pin guides. The 4.80 mm throat in each key controls shaft fit, giving 0.00 or 0.10 mm per face with the matched pin. All three pin heads seat flush in CAD and have a same-side release notch.

## Rolling print queue

1. Print the foot, default bottom key and one pin. Seat the key against the foot floor with the cross-holes aligned. Press the pin head flush by hand, lift gently by the key, then check that you can release it from the notch.
2. Print the two short coupons, a default top key and two more default pins. Seat the lower coupon on the foot and install its pin. Pin the top key into the upper coupon. Lift the plate off and check that the key stays in the coupon. Try the key the other way up, and check the spring fingers for whitening after removal. If the default binds, try the matched 0.10 kit.
3. Slice **one** full revision 11 leg with your usual PETG profile. Check the holes and stepped roofs in layer preview and verify support-free paths. The Mini export occupies about 155.35 × 155.35 mm before brim and skirt. Print on the supplied long flat.
4. Seat the leg on the foot and insert the middle pin. Pin the top key, seat an existing plate and repeat the edge-push test. Check that the corner sits square and that you can access all three pin heads before installing cardboard.
5. If the complete corner passes, print the other three one leg at a time. Check for rocking with the empty tote and check the bed, toolhead and tube travel before adding cardboard.

## Verification and rebuild

The [assembly checks](fit-checks.json) cover both eight-part assemblies, 28 part pairs per kit, upper key reversal, seating and capture, compressed pin insertion, relaxed retention, straight/diagonal plate fits, and the plate's independent lift path. The [mesh report](mesh-checks.json) records build bounds and volumes. The [printability screen](fdm-screen.json) assesses the changed parts in print orientation at 1.5 mm sampled wall thickness and 45° maximum downward overhang. The lower-joint and plate exports are compared directly to the baseline. Physical release force, cycle life, support-free toolpaths with your profile and four-corner stability await your tests.

From the repository root, use the [pinned environment setup](../skill-tests/setup.sh), then run:

```sh
# Export both fit kits, check the assembled geometry and screen the oriented parts.
export PYTHONDONTWRITEBYTECODE=1
p=models/tote-topper-210/revision-11
.tmp/skill-trials/cq/bin/python "$p/build.py"
.tmp/skill-trials/cq/bin/python "$p/verify.py"
.tmp/skill-trials/khana-env/bin/python "$p/screen.py"
```

[Editable joint dimensions](joint.py) · [Export script](build.py)
