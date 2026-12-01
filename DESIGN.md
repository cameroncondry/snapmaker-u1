# Tote Topper 210

Four printed corners support an inverted Sterilite 2248N4 with its rim 210 mm above the table. Cardboard panels block drafts around the A1 Mini. The rim, supported by an open frame, locates all four legs. This design has no cross-bracing. Check whole-frame movement and printer travel with the actual tote before use.

**Design principle.** Shoulders carry the tote's weight, keys locate the parts, and removable pins retain them during handling. Put selectable clearances in the cheap, replaceable hardware. A key should seat by hand without spreading a layer seam. The user can swap fits or leg lengths while keeping the other parts.

## V2 dimensions

Dimensions are millimeters. The [editable geometry](models/tote-topper/v2/geometry.py) defines the profiles. The [assembly view](models/tote-topper/v2/assembly.png) and [socket section](models/tote-topper/v2/socket-section.png) show their relationship.

| Feature | Geometry and purpose |
| --- | --- |
| Working heights | The 80 × 80 foot is 25.2 tall with a 3.6 sole. The leg is 181.2 shoulder to shoulder. The plate underside is at 206.4, and its 3.6 deck puts the rim seat at 210. Plate, foot and upright key each print 25.2 tall. The pin prints flat at 3.6. |
| Plate | Two perpendicular 30-long rim channels have 15.4 working width, a guided entry and 15-high guides. The owner's rim measured about 15 wide, 16.5 high and 1.8 thick. The socket axis lies 35 from each outside rim datum. The straight rim clearance to the boss is 2.2. Test the molded corner and the installed pin approach on all four corners. |
| Reversible leg | A 34.8 across-flats octagon prints on its broad diagonal face. Both ends have the same receiver and pin station. Two adjoining outward guides accept panels. The slicer controls midspan density. A trial 14 × 14 axial tunnel added 4.81 g of U1 toolpaths to the Amazon leg. Each socket has a pitched ceiling in print orientation. |
| Continuous wall | Build the guides outside the core. Blend their roots, preserve material through each socket collar, and maintain a continuous section behind each groove. Both current guide floors have a 7.35-deep rectangular witness entirely inside the CAD solid, extending to within 0.6 of either end. This dimension describes available material. Perimeters, layer bonding and infill determine what is printed there. |
| Cardboard | Select by measured stock. Amazon box target 2.75, working slot 3.00. Spool box target 1.75, working slot 2.00. Both have 3.8-deep guides. Each gauge offers measured thickness, +0.15 and +0.25. Preserve the upper panel edge at the tote rim. |
| Airflow | The common vent foot stops the panel at 25.2 above the table. This open band provides circulation while the panel blocks direct drafts. Either stock family also has a matching low foot with guides continuing to the sole, leaving a 3.6 air gap. Check the full travel of the bed, toolhead, cables and tubes. |
| Key | One reversible 25.2 key fits either joint. Engagement is 12.6 on each side with 0.20 axial tip relief and 0.9 lead-ins. Common socket is 16 across principal flats. Snug uses 0.10 per working face (15.8 key), Loose 0.20 (15.6 key). The relieved ceiling of the side-printed leg leaves local clearance. The plate guides all working faces. |
| Retention | One pin locks each key half. Four pins per corner. Fixed housing pass width is 5.65. Key throat is 4.80, central pocket 5.56. The pin body is 4.60 Snug or 4.40 Loose, with a 0.33-per-side central swell. Forks spring past the throat then relax in the pocket. Housing cheeks support both sides of the key. The head seats flush and the opposite end accepts the shared pusher. |

## Evidence and release boundaries

The [V1 release](models/tote-topper/v1/README.md) preserves the successful rim fit and historical 0.00 default. The owner split one side-printed PETG HF leg at the upper key and another easily along the cardboard cutouts. The owner saw slight corner lift. Neither lift nor nozzle diameter was isolated as the cause. Exposed infill after fracture alone cannot establish how well the undamaged part was bonded.

The [V2 build guide](models/tote-topper/v2/README.md) includes the print order, digital checks and physical acceptance tests. Inspect insertion, panel-root fracture, movement of the assembled frame and pin release before printing multiples. Keep major hardware generations together and record smaller iterations in Git history.
