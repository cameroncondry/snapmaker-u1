# Seven-day pocket pill box · solid Monday closure

**109.74 × 34.40 × 14.46 mm closed**, including the full-width keyring and reinforced grip. The tray is 32 mm wide. The day initials are on the floors of the seven equal wells. The lid carries the fingerprint, pill emblem and arrow.

![Closed and open box, labelled tray and repaired closure](assembled-preview.png)

## Start with the fit print

- [Three-day U1 fit project](fit-set.3mf) — 56.14 mm long, with the production Monday-end joint, through-slot, three catch positions, larger initials, all six ribs per side and a smaller pill emblem.
- [Seven-day U1 project](full-set.3mf) — complete tray and lid, print-oriented on one plate.
- [Monday-end close-up and before/after section](monday-joint.png) — the same cross-section through the upper shoulder in both revisions.

Open either 3MF **as a project** in Snapmaker Orca. Slot 1 is the tray, slot 2 is the lid, and slot 3 is the accent color. Expand **Tray** in the Objects list to change individual initials. Expand **Lid** to change the three symbols. Check the filament-to-tool mapping before printing. The projects include U1 settings and editable geometry.

Use plain PLA, a 0.4 mm nozzle, 0.16 mm layers and Arachne walls. The tray has five wall loops and the lid has three. The projects use 15% infill, a textured PEI plate, a prime tower and supports off. Print the tray wells-up and the lid decorated face-down. The flush inlays print in place.

## Monday joint and lettering

The previous tray had a cavity beneath the lip at each shoulder. Sampled gaps reached 1.33 mm in the area shown in the screenshot. The revised tray has a solid-backed, rounded receiver and a continuous rim beside Monday. The front edge of the lid follows a complementary profile, with a nominal 0.24 mm gap along the joint. The receiver adds 1.80 mm to the closed length. The cross-section in the close-up shows where the upper lip now meets the wall beneath it.

The bold, centered floor initials measure **6.27 mm tall** (6.50 mm for S), about double their previous height. Each accent is **0.91 mm deep**, leaving 0.55 mm of base material underneath. With the supplied settings, every initial has accent extrusion at six consecutive print heights: 0.68, 0.84, 1.00, 1.16, 1.32 and 1.48 mm. To view them, select **Filament** in Preview and move the layer slider through those heights.

## Fit and use

| Measurement | Seven-day geometry |
|---|---|
| Equal compartments | 12.20 mm clear along the row × 26.00 mm across at mid-depth, 11.60 mm floor-to-lid depth |
| Mouth | 12.92 × 23.12 mm at divider-top height, with 0.36 mm × 45° bevels and rounded corners |
| Capacity | Approximately 3.296 mL per well to the divider tops |
| Dividers | 1.20 mm thick, 0.48 mm top land and 0.24 mm to the closed lid |
| Keyring | Approximately 4 × 20 mm through-slot, front bar 2.80 mm thick at mid-height and 9.46 mm tall in the centre |
| Lid grip | 1.40 mm backing between ribs, 2.00 mm through their centres |
| Index pitch | 13.40 mm |

After cooling, clear burrs from the rail entrances. Start the open fingerprint end of the lid over the tray end **opposite the keyring**. Engage both rails and slide toward the keyring until the closed catch seats. Push in the arrow direction to expose the days. The lid slides fully off for filling and access to Sunday.

Sizing is provisional. Three rectangular gauges fit together in every well: an 18 × 8 × 6 mm piece laid crosswise with two 8 × 8 × 4 mm pieces side by side above it. Try your actual daily group in the fit print. Check that the lid seats evenly, cycles through the catches and holds when gently lifted. On the long print, close it over distinguishable inert pill-sized pieces in alternating wells, invert it over a tray and check that the pieces stay put.

## Verification

- Compared original and revised sections in the screenshot region. Sampled vertical intersections on a 0.125 mm grid across both upper Monday shoulders. The revised exported tray has continuous material under the shoulder surface at the sampled points.
- Reloaded the base and inlay STLs and both project archives. Checked mesh winding, volume, watertightness, degenerate faces, part assignments and bed placement. The separated inlay STLs contain multiple closed shells by design.
- Measured the seven cavities on the reassembled mesh. Their volumes agree within 0.003 mm³. Measured every divider gap, checked modeled pill fit and tested vertical removal at the corresponding opening position.
- Swept the exported lid in 0.5 mm increments through removal and at every exact index. The sampled intersections were confined to the paired detents, with about 2.46 mm³ peak rigid interference. Both fit and full pairs fit the U1’s 270 mm build volume.
- Sliced both projects in Snapmaker Orca 2.4.1, inspected wall toolpaths on both sides of the Monday closure, and counted the accent-filament layers for each tray initial. An additional 45° automatic-support slice checked the keyring separately. No support centreline crossed the slot or ran beneath the loop footprint. Automatic support appeared elsewhere. The CLI logged an exclusion-triangle diagnostic while completing the slices, and bed placement was checked independently.
- Actual print quality, pill fit, catch force, ring strength, carry retention and material suitability for direct medication contact remain unverified.

## STLs and editable source

For manual STL import, load a base and its matching inlays together **as one object with multiple parts**, retaining their common origin. The 3MF provides individual color assignments for the markings.

| | Tray | Lid |
|---|---|---|
| Seven-day | [Base](body.stl) · [Day initials](body-inlays.stl) | [Base](lid.stl) · [Symbols](lid-inlays.stl) |
| Fit pair | [Base](fit-body.stl) · [Day initials](fit-body-inlays.stl) | [Base](fit-lid.stl) · [Symbols](fit-lid-inlays.stl) |

[Parametric Python source](build.py). The constants and CLI arguments control compartment count, clear dimensions, wall and floor stock, divider gap and additional lid relief. The generator checks the 120 mm closed-length limit. The defaults are the verified configuration. The source uses Joywent’s original three-compartment pill-pattern 3MF and the installed Snapmaker Orca U1 system profiles. Use `--source` or `--profiles` if their locations differ.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install manifold3d==3.5.4 numpy==2.4.6 trimesh==5.2.0 matplotlib==3.11.2 scipy==1.17.1
.venv/bin/python build.py --count 7 --length 12.2 --width 26 --depth 11.6 --out custom
```

**Attribution.** Original design and icon artwork by Joywent, *Portable Pocket Pill Box/ Parts Box*. The original 3MF identifies the **MakerWorld Standard Digital File License**. This is a private local adaptation. Obtain the creator’s permission for redistribution or commercial use. [Original design](https://makerworld.com/en/models/2763721-portable-pocket-pill-box-parts-box#profileId-3068735) · [Original local 3MF](</Users/cameron/Downloads/3d-printing/original-downloads/3mf/单滑盖-3个隔间-v2-药盒图案.3mf>) · [Size reference](https://makerworld.com/en/models/1008412-bian-xi-ling-jian-he#profileId-1062649)
