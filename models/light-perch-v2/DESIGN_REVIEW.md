# Design-for-printing review — light perch V2

Reviewed 2026-10-26 against current manufacturer guidance and the actual V1 geometry. The dimensions below are design decisions for this project, not universal printer tolerances.

## What changed and why

| V1 issue | V2 response | Tradeoff or remaining check |
|---|---|---|
| Socket printed with its long axis perpendicular to the bed | Two longitudinal halves, each flat outside face down | Adds two cross-bolts and an assembly seam |
| Rotating lamp tabs and towers unwanted | Removed completely; no replacement restraint | Lamp retention remains undecided |
| Sharp handling edges | Main 0.6 mm edge chamfers, smaller opening lead-ins | Functional bearing seats remain flat |
| Turning the old closed socket onto its side creates an enclosed channel roof and poorly supported flange | Open half-channels; flange and body share the same outside bed plane | Small local hardware bridges still need slicer inspection |
| Load concentrated through narrow sleeve/flange transitions | Broad sloping shoulders; thicker sleeve walls | More material than the old lower part |
| Lug roots can concentrate bending stress | 2 mm internal root radii | Does not quantify strength |
| Horizontal mounting-hole roofs | Small 45-degree teardrop relief around nominal M4 clearance | Holes are not perfectly circular in the socket |
| Uncertain printed fit | Channel-up split coupons at three sizes | Requires physical test with this printer and PETG |
| Concealed screw tips and nuts | Explicit nominal hardware-envelope collision checks | Actual hardware dimensions and print tolerances still apply |

## Orientation and the load path

In assembly coordinates the upright runs along Z; the halves split on the XZ plane. Each half prints on its outside Y face. Thus the upright's length and the sleeve-to-flange shoulders lie in the print plane. This avoids repeating a layer joint across the entire sleeve at every height, as in V1's upright socket. The lower cross-bolts join the halves, and the four tray screws tie them together at the flange.

This is an engineering inference from the geometry and FDM's directional behavior, not a measured strength improvement. Forces normal to the split, flange prying, fastener bearing, and PETG creep still matter. Unknown lamp mass and reach prevent a defensible load rating. There is no single orientation that makes every possible load equally favorable.

## Source-backed principles

Prusa recommends considering splitting parts and print orientation during modeling, allowing for tolerances, and using chamfers where a bed-facing fillet would create a steep overhang. V2 applies those principles to its open channels, edge breaks, and fit coupons. [Prusa: Modeling with 3D printing in mind](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135?product=core-one).

Protolabs describes FDM's directional weakness, bridge sag, hole-size variation, and the benefit of splitting/reorienting parts. It also recommends edge relief on bed-contact edges. V2 addresses the large hidden channel bridge geometrically; the small nut-slot bridges remain a process check. The manufacturer guidance does not establish a specific clearance or load capacity for this model. [Protolabs Network: How to design parts for FDM 3D printing](https://www.hubs.com/knowledge-base/how-design-parts-fdm-3d-printing/).

Markforged's design guide also discusses aligning load paths with the print plane, splitting parts, maximizing bed contact, and using smooth transitions. Its reinforcement-specific strength claims do not transfer to unreinforced PETG; only the general design principles informed this review. [Markforged: Composites Design Guide](https://static.markforged.com/downloads/CompositesDesignGuide.pdf).

## Validation limits

CAD and mesh checks establish a coherent manufacturable shape, nominal clearances, and file integrity. They do not establish toolpath quality, layer adhesion, fracture load, or stability of the rack. The installed slicer's command-line process crashed during the attempted check, so generated-support requirements remain to be inspected in the user's slicer. V2 intentionally postpones lamp retention.
