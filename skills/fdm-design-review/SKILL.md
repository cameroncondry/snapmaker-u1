---
name: fdm-design-review
description: Review functional FDM parts and assemblies for printable geometry, mating fits, and part-specific calibration. Use during CAD design, revision, or pre-print review, including for the Snapmaker U1 and Bambu Lab A1 Mini.
---

# FDM design review

Start with the project rules, current CAD, and last physical result. For a review-only request, return findings and proposed changes. Follow the owner's workflow for slicing and printing.

## Tolerances and print limits

Use project-specific values where established. Apply the PETG screens below in print orientation. For an exception, identify the feature, its coordinates and adjacent faces, then inspect its section and toolpaths.

| Parameter | Rule | Verification |
|---|---|---|
| Wall thickness | Screen at **1.5 mm minimum** for functional PETG | Section the thinnest ligament. Distinguish a tapered edge from the wall carrying the load. |
| Downward overhang | Screen at **45° maximum from vertical** | Inspect the preceding layer for support. Measure the actual unsupported interval on bridges. |
| Per-face clearance `c` | For opening width or diameter `D`, size the centered plug to `D - 2c`. Offset and measure the assembled gap normal to every working face, including diagonals. | **0.10 mm per face** is a coupon starting point on a tuned machine. Zero is nominal line-to-line. Assign fit labels after physical testing. |
| Shell thickness | **1.6 mm starting target** | Round up to whole paths using actual line width, e.g. four at 0.42 mm or eight at 0.22 mm. Verify the sliced feature. |
| Top and bottom skins | **1.0 mm starting target** | Five layers at 0.20 mm or nine at 0.12 mm. Check both skins. |

## Design and measure

- Anchor critical dimensions to calipers, a drawing or verified mating geometry. Mark estimates from photos. Turn the intended function into a repeatable check, such as a lid seating fully while a cable stays accessible.
- Protect proven interfaces and compare their exports with the working baseline. Name each fit by its mating faces. Set side clearance, floor relief, lead-in, spring travel, detent pocket and panel thickness independently. For selectable fits, put the variation in a replaceable part when practical. Rebuild the changed part and its coupon.
- Check insertion, seating, retention and removal with neighboring parts present. Measure bearing contact area. Check a latch's relaxed shape and room to flex. Orient loaded features for layer strength. Chamfer exposed edges and entries, preserve seating lands, and radius flexure roots.

## Verify the delivered part

- **Check scale on import.** Record how you know the source units. If they're unknown, check a feature against a known physical dimension before rescaling. Reopen the export and measure that same feature again.
- **Keep the pieces that belong.** Before cleaning up an imported mesh, identify the disconnected pieces the design needs. Reopen the cleaned export and make sure each one is still there, including small inserts, markings or separate shells.
- **Geometry.** Reimport the exports. Check units, dimensions, intended solid count, watertight meshes and agreement with CAD. Inspect the underside and section the working joint. Repeat the same measurements across revisions.
- **Toolpaths.** Compare revisions at the same machine, nozzle, material and process settings. Use the owner's slice when they handle slicing. Flag unavailable checks. Verify emitted height, bed contact and footprint including brim or skirt. Inspect where each island starts, closing roofs, thin walls and support settings versus actual support extrusion. Record shell, skin and infill for stiffness comparisons.

## Interpret a fit test

- Label coupons and vary one interface per test. Match the production bed face, XY angle, seam, shells, material and feature speed. For interchangeability, test same-printer pairs before swapping parts.
- Measure both cooled pieces in X and Y above first-layer flare. Check axial bottoming separately. If only the entrance binds, inspect flare and seam. If the working throat binds, compare each mating face with CAD.
- When independent coupons repeat an error, isolate one calibration variable before proposing a profile change. A photo can suggest several causes. The owner controls profile changes.
- Deliver the editable source, printable file, measured result and smallest unresolved physical test. For latches, test release force and cycle life. Record the physical outcome against the revision.
