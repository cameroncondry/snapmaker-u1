# CAD design and validation

These instructions apply to original models and authorized local adaptations. Project approval and Git rules remain in [AGENTS.md](AGENTS.md).

## Preserve working evidence

- Keep the source, exports and parameters of a physically successful version unchanged. Make refinements in a named revision with a clear delta and a link to its baseline.
- Record user-reported fit, material, printer/nozzle when known, and failure observations. Do not turn a manual strength check into a load rating or claim that a whole assembly was tested when only a coupon was tested.
- Keep measured dimensions, design allowances and unverified assumptions separate. Preserve successful clearances until testing shows a reason to change them.

## Design the function before finishing the shape

- Describe assembly, load paths, retention and likely failure modes before modeling. Check lateral stability as well as vertical strength.
- Choose print orientation with layer adhesion in mind. Use broad roots and continuous gussets instead of thin fins under bending or peeling loads.
- Design lead-ins around the fitted throat, not by scaling the whole part. Check the mating part's clearance throughout insertion, not just its final position.
- Finish exposed edges consistently. Blend wall and reinforcement terminations; apply boundary finishing to the combined shape so chamfers do not leave unsupported lips or slivers.
- Keep supports and assembly practical. Identify hardware and required access. Do not add mechanisms without a demonstrated need.

## Validate actual output

- Measure features on the generated solid, not merely the input constants. Probe mating clearances, interference, wall sections and insertion paths.
- Check valid solids, intended component count, watertight and consistently wound meshes, positive volume, build volume, and bed contact in the delivered orientation.
- Reimport STEP and compare its dimensions and volume with the exported mesh where STEP is supplied. Validate exported 3MF geometry against STL.
- Inspect multiple actual-geometry views, including the underside and functional interfaces. A single attractive perspective is insufficient.
- Inspect sliced layers for unsupported islands, bridges, narrow walls and unexpected toolpaths. If slicing cannot be completed, report it explicitly; mesh validity is not proof of printability.
- Specify shell and top/bottom thicknesses in millimeters across nozzle sizes. Keep the user's calibrated printer/material profile unless changes are authorized.
- Deliver editable source, named printable parts, dimensions, a useful fit coupon, preview, checks and explicit physical-test limits. Use pinned dependencies and the repository's ignored .tmp directory for temporary environments.

## Review and iteration

Apply the [FDM design review skill](skills/fdm-design-review/SKILL.md) to new and revised printable models. Use the independent review required by AGENTS.md. Preserve the baseline and record what changed, which checks passed, and the next smallest physical test. Do not recommend a full batch before fit and assembly tests pass.

These project-specific instructions adopt general CAD verification practices; no third-party skill is installed. Research reference: https://github.com/ColinE0/cad-parts (published checks and physical outcome records; its Windows runner is not adopted here).
