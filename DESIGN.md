# Tote Topper 210

Four printed corners support an inverted Sterilite 2248N4 with its rim 210 mm above the table. Cardboard panels block drafts around the A1 Mini. The rim, supported by an open frame, locates all four legs. This design has no cross-bracing. Check whole-frame movement and printer travel with the actual tote before use.

**Design principle.** Shoulders carry the tote's weight, keys locate the parts, and removable pins retain them during handling. Put selectable clearances in the cheap, replaceable hardware. A key should seat by hand without spreading a layer seam. The user can swap fits or leg lengths while keeping the other parts.

## V2 dimensions

Dimensions are millimeters. The [editable geometry](models/tote-topper/v2/cad/geometry.py) defines the profiles. The [assembly view](models/tote-topper/v2/cad/assembly.png) and [socket section](models/tote-topper/v2/cad/socket-section.png) show their relationship.

| Feature | Geometry and purpose |
| --- | --- |
| Working heights | 80 × 80 foot, 25.2 overall, 3.6 sole. Leg 181.2 shoulder to shoulder. The plate underside is at 206.4. Its uninterrupted 3.6 deck seats the rim at 210. Foot and upright key print 25.2 tall, pins 3.6 tall. |
| Stackable plate | Four 15-high rim guides and the center receiver finish at 18.6 overall. The receiver tapers directly to its top face. Stack bare plates in the same orientation on four guide lands and the receiver. Two plates occupy 37.2 in height. See the [stack](models/tote-topper/v2/cad/stacked-plates.png) and [pinned section](models/tote-topper/v2/cad/plate-pin-section.png). |
| Rim interface | Perpendicular 30-long channels have 15.4 working width, beveled entries and sloping roots meeting the top boundary of the deck chamfer. The owner's rim measured about 15 wide, 16.5 high and 1.8 thick. Socket center lies 35 from each rim datum. Test the molded turn at all four corners. |
| Reversible leg | Side-print the 34.8 across-flats octagon on its broad diagonal face. Both ends have identical sockets and pin stations. The slicer controls midspan density. Flat-ended housing passages print vertically in this orientation. |
| Cardboard guides | Machine two adjacent 3.4-deep grooves into the leg envelope. Each starts on a broad facet, offset 3.5 from the post centerline, with a 0.35 mouth break. The 2.75 board uses a 2.75 slot. The 1.75 board uses a 1.70 slot, a nominal 0.05 squeeze. The compact gauge carries these finished widths. The owner preferred the nominal slot on both earlier gauges. A clean 2.75 edge fit well. Thin stock varied, and the Inland sample was already tight at 1.75. Confirm the 1.70 fit on the intended stock before a full leg. A full-length 5.0-deep material witness behind each groove fits inside the solid. The shortest measured distance from either cut to the socket is 5.50, including the entrance. |
| Draft gap and foot | Cardboard meets the underside of the solid deck at 206.4. The vent foot presents a continuous pyramid-to-octagon surface and stops panels at 25.2 above the table. The optional low foot cuts slots inside the same pedestal and stops panels at 3.6. |
| Key | One 25.2 key fits both joints and can be inserted either end first. Engagement 12.6 per side, 0.20 axial tip relief, 0.9 end lead-ins. Socket 16 across principal flats. Snug uses a 15.8 key (0.10 per face), Loose 15.6 (0.20). Both keys share the same pin throat and pocket. Key-to-housing and pin-to-key fits can be chosen separately. |
| Retention and release | Two pins per key. Each axis is 7.2 from its joint shoulder. The plate axis clears the deck by 3.6, with 1.8 beneath the head. A flat floor indicates orientation, a pitched housing roof supports printing and bearing cheeks flank the key. The head seats flush in a 6.70 pocket. A 4.80 throat retains the central swell inside a 5.56 key pocket. The upper key crown bridges at most 3.14 between its sloping shoulders to preserve the key end wall. |
| Pin feel | Snug/Loose working widths are 4.60/4.40. Both span 3.6 in print Z and share a pusher. Snug uses a 1.14 straight slit. The earlier unmarked comparison pin uses 0.95. Both taper to 1.30 at the tips and have a relieved root. The owner found both production clearances loose and preferred the springback of the 0.95 slit. |
| Perfect pin | One recessed line on the flush head. The −0.12 per-face interference gives 5.04-wide lands at the 4.80 throat. The 5.46 peak has 0.05 per face in the 5.56 pocket. Spring slit 0.85, tip opening design 1.66, head recess 0.32 deep. Perfect corner hardware uses two existing Snug keys and four Perfect pins. |
| Physical fit reference | The three-dot −0.10 trial (5.00 lands, 5.40 peak) gave the best snap. The owner observed open prongs when seated, roughly 1 mm of axial movement, and slightly looser retention in the U1-printed key. The one-line Perfect retains the trial's ramp lengths and fork, with wider lands and a larger bump for the next physical comparison. |

## Evidence and release boundaries

The [V1 release](models/tote-topper/v1/README.md) preserves the successful rim fit and historical 0.00 default. The owner split one side-printed PETG HF leg at the upper key and another easily along the cardboard cutouts. The owner saw slight corner lift. Neither lift nor nozzle diameter was isolated as the cause. Exposed infill after fracture alone cannot establish how well the undamaged part was bonded.

For the one-line Perfect pin, a 1.50° inward rotation per prong in the CAD motion check gives about 0.009 mm of side clearance through the throat and 0.031 mm between the compressed tips. The relaxed peak has 0.05 mm of nominal clearance per face when seated. Insertion force, release force and printed springback require the single-pin bench test.

The [V2 build guide](models/tote-topper/v2/README.md) includes the print order, digital checks and physical acceptance tests. Inspect insertion, panel-root fracture, movement of the assembled frame and pin release before printing multiples. Keep major hardware generations together and record smaller iterations in Git history.
