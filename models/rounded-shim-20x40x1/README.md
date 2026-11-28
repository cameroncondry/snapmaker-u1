# Rounded shim — 20 × 40 × 1 mm

Overall dimensions: **20 mm wide × 40 mm long × 1 mm thick**.
The insertion end is a full semicircle (10 mm radius); the two rear corners have 2 mm radii. The rounded tip is in the top-view outline. Thickness is constant, with flat top and bottom faces, rather than a wedge or a thickness taper.

- `shim_20x40x1.stl`: print file, in millimetres, lying flat at Z = 0.
- `shim_20x40x1.step`: editable CAD exchange file.
- `preview.png`: top view and perspective of the actual CAD geometry.
- `build_model.py`: parameterized CadQuery source.
- `validation.json`: geometry checks and verification limits.

Print flat on the broad face, rounded nose pointing horizontally. At 0.20 mm layers, the 1 mm thickness is five layers including a 0.20 mm first layer. No support geometry is needed. Use solid layers throughout this thin part and your calibrated filament profile. Actual printed thickness and fit must be checked on the bar assembly; reduction in wobble has not been physically verified. No slicer or printer settings were changed.

To rebuild with Python and the dependencies in `requirements.txt`:

```sh
python build_model.py
python render_preview.py
```
