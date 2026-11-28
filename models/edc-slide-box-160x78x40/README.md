# EDC sliding box - 160 x 78 x 40 mm internal preview

This is the larger version of the user's successfully printed PETG HF card box. **40 mm is a depth preview, not a final depth decision.** The requested dimensions are interpreted as internal dimensions, consistent with the earlier deck adaptation.

- Inside: 160 x 78 x 40 mm nominal. The original floor fillets reduce usable space near the corners.
- Outside closed: 166.8 x 84.8 x 44 mm.
- Body print height: 42 mm; lid print height: 8 mm.
- Nominal rectangular capacity: 499.2 mL; actual usable volume is slightly less due to rounded corners.
- Original wall and floor stock, edge rounding, sliding rails, detents and finger grips retained. No logo. Only straight spans were extended.

## Preview and files

`preview.png` shows open and closed geometry at the same scale.

`edc-slide-box-body-mini.3mf` and `edc-slide-box-lid-mini.3mf` each contain one part centered on the Mini's 180 mm bed. Import as geometry with your own dialed-in 0.2 mm PETG HF profile, at 100% scale. These files contain no printer settings or G-code. The matching STLs are alternatives.

The 166.8 mm length leaves 6.6 mm to each bed edge when centered. Separate plates allow a modest brim; inspect the slicer preview for the brim, skirt and any machine-specific excluded area. No brim has been baked into the geometry.

## Phone fit remains unverified

Google lists the bare Pixel 10 Pro as 152.8 x 72 x 8.6 mm. dbrand's Ghost 2.0 page describes 1.8 mm side thickness but thicker corner bumpers; it does not provide full outside dimensions. Do not infer a confirmed cased-phone fit from the 1.8 mm figure. Measure the widest and longest points of the actual case, including the bumpers, before finalizing the footprint.

- https://support.google.com/pixelphone/answer/7158570?hl=en
- https://dbrand.com/shop/ghost/pixel-10-pro-clear-cases

## Validation

See `verification.json` for measured mesh bounds, volumes, baseline contact and lid travel tests. Both parts are checked for watertightness, winding, positive volume and Mini bed bounds. A cavity section checks the requested 160 x 78 mm dimensions. Lid travel is sampled every 0.5 mm and compared with the original detents, rather than claiming zero contact in a friction-fit mechanism.

Physical fit, larger-box wall stiffness, warping and PETG HF slicing are not yet tested. There is no promise that the longer lid will feel identical to the small lid, even with unchanged rail cross-sections.

## Regenerate or change depth

Python 3.12 is required by the pinned `requirements.txt`. The generator reuses `../poker-deck-box/build.py` as its geometry helper and reads the original mixed U1 project at `/Users/cameron/Downloads/3d-printing/prepared-projects/u1-edc-slide-box.3mf`, plate 5. Preserve those dependencies. Use `--depth`, `--length`, `--width` and `--out` to create another variant without overwriting this one.

This is a private adaptation of the user's existing source. Per-plate creator/license provenance in the mixed source project remains unverified; do not redistribute based on its mixed-project metadata alone.

## Review result

A separate read-only reviewer checked the exported STLs and 3MFs, cavity dimensions, floor-to-lid depth, closure contact, bed bounds and final previews. No blocking findings remain. Bambu Studio imported each project as one manifold part. A 30 mm depth test also passed and confirmed that preview labels update with dimensions.

During preparation, the default Python was too old for the pinned packages, and the initial painter-order preview showed hidden triangles through flat faces. Python 3.12 and depth-buffered rendering resolved these. A future reusable CAD rule could require checking the interpreter version and validating previews at a second parameter value; no AGENTS.md was changed.
