# Tote Topper 210 - Revision 08

The three existing plates fit this design. Their STL and 3MF files are carried forward byte for byte. The plate bears directly on the post at 205 mm, keeping the tote's rim seating height at 210 mm.

The 180 mm post has a uniform 44 mm envelope. The 12 mm bed-facing chamfer gives it a 17 mm first-layer contact strip. Two adjacent 3.5 mm wide, 6 mm deep grooves receive the cardboard. A 0.4 mm chamfer eases each groove mouth. Both groove openings face up during the print. Orient the two groove faces toward the panels when positioning each assembled leg.

## Parts and next prints

1. On the U1, print [one lower post coupon](02B-lower-post-and-card-coupon-side.3mf), [one upright base peg coupon](02C-base-peg-coupon-upright.3mf), and [one cross-pin](03C-lock-pin.3mf). Check that the post seats on the shoulder, the pin slides through, and your cardboard slides into both grooves. Try the keeper and check that you can remove it by hand.
2. Print [one upper post coupon](02A-upper-post-coupon-side.3mf) and [one upright plate locator](03D-plate-locator-upright.3mf). Test them with one of the existing plates. Check for flush seating and lateral rock.
3. If both pass, print [one full side-print post](03A-post-side-U1.3mf) and [one upright base](03B-base-upright.3mf). Reuse the tested pin and locator. Lay the cooled post on a flat surface to check for warp and test the complete joint before making the other three sets.
4. Assemble all four supports with the empty tote on a table. Check for rocking and sliding, then make sure the Mini's bed, toolhead, cables and tubes can travel freely.
5. Cut and slide in cardboard with the plates and tote lifted. Panels are draft screens. Leave ventilation and access around the printer.

The [plate download](01-corner-fit-saddle.3mf) is there if you need a fourth. Use your calibrated PETG profile and keep the delivered orientation. For a functional setup, aim for about 1.6 mm of wall shell and 1.0 mm of solid top and bottom skin, using extrusion widths and layer heights from your profile. Use the same settings for the fit coupons and full parts. The post and its coupons print with the long chamfer on the bed. Start with a 5 mm outer brim on the full post and keep the two channels facing up. Print the base and locator upright and the pin flat. [Digital checks](QA.txt) record the support-free dry slices and their small bridges.

## Joints

The upright base has a 24.30 mm peg and a 44 mm bearing shoulder. The peg seats 15 mm into a 15.5 mm deep, 24.50 mm socket. The top locator seats 15 mm into its socket and projects 4.5 mm into the old plate. A seated locator sits nominally 0.5 mm below the plate's rim seating surface. Load goes into the post end and base shoulder. The 0.10 mm nominal clearance applies to the flat faces. The socket corners are open enough to keep the roof at 45 degrees in print orientation.

Line up the pin holes and slide the pin through the lower post and base peg from the corner away from the panels. Bend a short scrap of 1.75 mm filament through the exposed keeper hole. The pin blocks separation and the scrap stops the pin from sliding out. Plan access to both ends at the rear corners. The keyed joints and keeper are still subject to physical testing.

## Build and verify

Run `python build_model.py` and `python check_geometry.py` here with Python 3.12 and the pinned dependencies in `requirements.txt`. The generator uses the prior plate and key source and writes geometry-only 3MFs, STL, [an assembly STEP](tote-topper-210-assembly.step), [validation data](validation.json) and previews. The STEP is in assembled orientation.
