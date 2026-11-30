# Tote Topper 210 · Revision 12 service parts

**Print one [push-out tool](common/pin-pusher.3mf) first.** Use it on the installed revision 11 pin. The same tool serves both fit kits and all three pin locations.

## Choose a kit

| Clearance per face | Reversible top key | Reversible bottom key | Pin, one per file |
|---|---|---|---|
| 0.00 mm | [24.50 mm](fit-0p00/top-key-0p00.3mf) | [24.50 mm](fit-0p00/bottom-key-0p00.3mf) | [4.80 mm shaft](fit-0p00/pin-0p00.3mf) |
| 0.10 mm | [24.30 mm](fit-0p10/top-key-0p10.3mf) | [24.30 mm](fit-0p10/bottom-key-0p10.3mf) | [4.60 mm shaft](fit-0p10/pin-0p10.3mf) |

Use the [revision 11 common parts and coupons](../revision-11/README.md#print-files). One assembled corner takes one top key, one bottom key and three identical pins. Every linked printable also has an STL beside it. The pusher is shared by the entire set. [Pin and pusher alignment](pin-and-pusher.png)

Both ends of the top key have a **0.90 mm × 45° lead-in** (formerly 0.45 mm). The bottom key has **1.00 mm × 45°** at both ends (formerly 0.50 mm). The flats, lengths, pin axes, bores and housing interfaces retain their revision 11 dimensions. The wider entry helps it start square. If it binds along the full working flat, try the 0.10 mm key. The plate fit and lower-joint fit can be chosen independently.

The revision 12 pin spreads the same **0.38 mm barb rise over 3.30 mm** on its withdrawal side (formerly 1.70 mm). The head, forward ramp, shaft width, peak height and fork gap carry over. This change targets easier release while retaining a positive catch. Release force and spring life need a printed test.

## Rolling print queue

1. Let the 0.10 mm comparison finish. Check whether the fork has a visible slit while loose, while seated, and after removal. If the ends touch only while seated, note which pin and joint. A closed-looking end alone cannot distinguish a fused slit, compression or the viewing angle.
2. Print the pusher flat. Lift off the tote and unload the corner. Support the foot or leg, orient the square nose with the diamond-shaped opening opposite the head, and press it straight onto **both tips together**. Push by hand until you can grip the exposed head and withdraw the pin. Keep the head side clear. If the tool bows or the fingers whiten, stop and inspect the loose comparison pin before applying more force.
3. Print one revision 12 top key in the clearance you just tested. Try it from either end in an existing plate. Feel for the point where it goes from the lead-in to the full-width flats. Compare both sizes if the working section still binds.
4. Test a revision 12 bottom key and matching pin in your foot and lower coupon. Check that it holds when lifted, releases with the tool, and springs back after several cycles. Repeat at the upper coupon before batching.
5. Assemble one [revision 11 leg](../revision-11/README.md#print-files), top key, bottom key and three pins. Check the real access to the back of each pin before fitting cardboard. Continue the remaining corners once the first one holds and releases as intended.

## Orientation and fit evidence

Keep the keys upright in the supplied orientation for this comparison. The shoulder carries the tote's weight. The keys locate the joint and take bending if the leg is pushed sideways. A side print could improve resistance to splitting under some bending directions, but one tested width would move from XY to Z and the bore roofs and bed contact would change. Side printing is a separate test if a key develops a split. Print the pins and tool flat so their lengths run along the layers.

Reported dimensions were **24.48 × 24.42 × 19.52 mm**. That height is consistent with the earlier 19.50 mm locator. The pinned top key in revisions 11 and 12 is **26.00 mm** tall, and the bottom key is **43.00 mm**. Against a 24.50 mm target, the two reported widths fall short by 0.02 and 0.08 mm. The fit in the printed socket is the deciding measurement.

## Checks and rebuild

The [fit report](fit-checks.json) checks all three stations against the revision 11 assembly, clearance on the working flats, end-for-end reversal, pin retention and the pusher's swept clearance for a 27 mm push. The [export report](mesh-checks.json) and [PETG screen](fdm-screen.json) cover seven printable parts. Inspect the slit and the first layers of both lead-ins in your own slice. CAD geometry does not measure pull-out force or certify layer strength.

From the repository root, use the [pinned tool setup](../skill-tests/setup.sh) and then run:

```sh
# Generate the seven printables, verify compatibility and screen them in print orientation.
export PYTHONDONTWRITEBYTECODE=1
p=models/tote-topper-210/revision-12
.tmp/skill-trials/cq/bin/python "$p/build.py"
.tmp/skill-trials/cq/bin/python "$p/verify.py"
.tmp/skill-trials/khana-env/bin/python "$p/screen.py"
```

[Editable geometry](parts.py)
