# Poker deck box - tuck box, no logo

Open **poker-deck-box-mini-layout.3mf** as geometry using your existing A1 mini 0.2 mm PETG profile. This is a geometry-only 3MF, not a saved printer/process preset and not G-code. The two parts are placed on a 180 x 180 mm bed, with their intended print faces down. Use 100% scale. No logo is included. Separate body and lid STLs are also supplied.

## Fit

- Measured tuck box: **92.94 x 66.94 x 17.94 mm**, including whatever wrapping was present when measured.
- Nominal inside dimensions: **94 x 68 x 19.5 mm**.
- Length and width allowance: **1.06 mm total**, or 0.53 mm per side when centered.
- The original 2 mm rounded floor transitions are retained. A sharp-cornered digital copy of the tuck box fits with its bottom 1 mm above the flat floor, leaving 0.56 mm to the lid. The real cardboard corners may let it sit slightly lower.
- Body outside dimensions: **100.8 x 74.8 x 21.5 mm**. Lid print dimensions: **100.8 x 74.8 x 8 mm**. Closed outside height: **23.5 mm**.

The rectangular middle spans were extended; the original corner shapes, wall/floor thicknesses, sliding rails, detents, exterior grip texture and three added finger-traction recesses were retained. The CM logo was omitted as a separate component, without leaving a logo-shaped hole. The original source was not altered.

## Original file

`/Users/cameron/Downloads/3d-printing/prepared-projects/u1-edc-slide-box.3mf`

**Plate 5: sliding lid box**. Objects 4 and 10, normal parts 3 and 7; the excluded CM logo was part 8. This plate is the Caffpack pouch box. The source project contains six different box plates, which is why its generic filename was hard to identify.

## Digital checks

- Original and modified models loaded as valid Manifold solids.
- Both exported STLs reloaded as watertight, consistently wound meshes with positive volume.
- Bambu Studio 2.9.1 imported the delivered 3MF and reported each object as one manifold part.
- Both parts fit on the Mini bed, spanning X 10.6-169.4 and Y 39.6-140.4 mm.
- Sharp-cornered measured-deck gauge: zero solid intersection with body and closed lid at the tested position.
- Sliding lid sampled at 0.5 mm intervals: peak modeled contact 2.92434 mm^3, matching the original detents to numerical precision. This is intended source contact, not a claim of zero-interference sliding.
- The command-line slicer preview export crashed; the supplied image is a mesh render.
- No physical fit test or PETG slice has been completed. Keep your tuned profile and inspect the first slice. The saved source Mini profile was PLA, so it was deliberately not copied into this file.

`verification.json` records dimensions and baseline-relative checks. `preview.png` is an illustrative mesh render; visible triangular shading is a rendering artifact, not a texture added to the design.

## Regenerate

`build.py` accepts `--length`, `--width`, `--depth`, `--source`, and `--out`; dimensions are nominal internal dimensions. It retains the measured-deck gauge check for this particular deck. Build dependencies are pinned in `requirements.txt`.

Private local adaptation of the user's existing project. The related saved parametric project credits TuTu and the MakerWorld Standard Digital File License; exact per-plate provenance in the mixed U1 project has not been independently established. Do not redistribute the derivative on the strength of that mixed-project attribution.
