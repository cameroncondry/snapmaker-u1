# V3 — community quality-of-life review

Reviewed 2026-10-26. Community suggestions are treated as practical experience, not proof of strength or universal tolerances. Dimensions and the choice of features below are specific engineering judgments for this model.

## Suggestions applied

| Idea | Application to the perch |
|---|---|
| Make split parts easier to align | Two shallow printed keys with chamfered tips; one mating pocket has extra clearance along the key-to-key direction |
| Identify components and versions directly on prints | Recessed FRONT/REAR and V3 labels on the halves, FRONT on the tray underside |
| Avoid looking up hardware sizes during assembly | M4x10 and M4x30 engraved near their respective areas |
| Keep tolerance samples identifiable | Actual bore dimension engraved on each split-fit coupon |
| Test hardware before committing to a long print | Small M4 test block for the head recess, nut pocket, and nut-loading slot |
| Make initial assembly forgiving | Retained hole/nut-entry lead-ins, bed-edge chamfers, open channels, and nut slots from V2 |

The M4x10 and M4x30 screw sizes were already compatible with the user's list. V3 makes that selection explicit and checks it in the source. The user also confirmed cylindrical socket-head screws and standard M4 nuts.

## Sources and how they informed the design

In a first-hand functional-printing discussion, contributors describe using alignment features, allowing for fit variation, and considering later separation of mated parts. V3 applies the alignment and clearance ideas with shallow printed keys; it does not assume the tolerances reported for another user's printer apply here. [r/functionalprint: printed alignment design tricks](https://www.reddit.com/r/functionalprint/comments/103qqdh/).

Forerunner's engineering guide explains how a slot can accommodate spacing error between locating features and stresses chamfered entrances. Its example specifically recommends slots for much larger pin spacings. V3 adopts the general clearance principle conservatively for this small joint; it does not copy the guide's press-fit dimensions or machining recommendations. [Forerunner 3D Printing: dowel-hole design guide](https://forerunner3d.com/design-guide-for-using-dowel-holes-in-3d-printed-parts/).

Prusa documents adding labels, notes, and version identifiers directly to printable models. V3 embeds its markings in the CAD itself and recesses them, keeping bearing surfaces and bed contact free of raised lettering. [Prusa: Text tool](https://help.prusa3d.com/article/text-tool_399460?product=prusaslicer).

A community design discussion recommends deciding hardware and orientation early, considering actual fit tolerances, and addressing horizontal-hole roofs. V3 retains V2's metal nuts, side-print layout, and small roof relief, and adds an actual-hardware fit sample. [r/3Dprinting: design-for-printing workshop suggestions](https://www.reddit.com/r/3Dprinting/comments/14wqfay/).

## Deliberate scope

No substitute lamp restraint was added. The keys only align the two socket halves and do not touch the lamp. No heat-set inserts, printed threads, pause-to-insert nuts, glue, new screw sizes, or extra main assembly parts are required. Nut loading remains accessible before closing the halves. More aggressive press-fit nut retention was not adopted because the actual printed fit has not yet been tested.

The keys have clearance rather than being snap fits. They are assembly guides, not load-rated structural fasteners. Both V3 socket halves must be used together; a V2 rear half lacks the receiving pockets. Bed-facing lettering may need a clean first-layer profile to remain legible. The M4 test block checks dimensions, not the strength of the full flange or the printability of every feature in the socket's orientation.

## Verification

All generated solids and meshes are checked for validity, watertightness, connectivity, and positive volume. Assembled parts, including the new locating keys, are checked against one another and against the idealized bar, lamp base, rod, and nominal hardware. The STEP assembly is reimported and checked. Physical assembly, PETG creep, lateral load capacity, and slicer toolpaths remain unverified; community advice does not replace those checks.
