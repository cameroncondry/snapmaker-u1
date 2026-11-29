#!/bin/bash
# Rebuild the three isolated tests with the pinned sources described in README.md.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")"
repo="$(cd ../../.. && pwd)"
work="$repo/.tmp/skill-trials"
cq="$work/cq/bin/python"
native="$work/khana-env/bin/python"
khana="$work/khana-env/bin/khana"
export MPLCONFIGDIR="$work/mpl"
validation_dir="$(mktemp -d "$work/validation.XXXXXX")"
export TOPPER_REPORT_DIR="$validation_dir"

# Refuse a different recorded upstream revision.
test "$(cat "$work/3d-printing-skill/source-revision")" = 54e837a8f372833962bdb68e543756d14c85b320
test "$(cat "$work/cad-skill/source-revision")" = ebc80490a67b566b30c4a22407acd9f569650958
test "$(cat "$work/cad-khana/source-revision")" = 99ef3863e92b7c167e43e65f3026e2dd4aac3374

# Transfer the unchanged design between the two CAD kernels via exact STEP.
"$cq" common.py
"$native" 01-trilly/foot.py
"$native" 03-khana/export_parts.py
"$cq" build.py
"$cq" sections.py
"$cq" "$work/3d-printing-skill/scripts/mesh_info.py" 01-trilly/03B-base-upright.stl > 01-trilly/mesh-check.json
"$khana" check 01-trilly/check_joint.py:assembly --out "$validation_dir/trilly-joint"
"$khana" check 03-khana/assembly.py:assembly --out "$validation_dir/native-good"
cp "$validation_dir/trilly-joint/mechanism.json" 01-trilly/assembly-check.json
cp "$validation_dir/native-good/mechanism.json" 03-khana/mechanism.json

# A failed control is expected and only counts if the intended claim was rejected.
if "$khana" check 03-khana/assembly.py:oversized_peg --out "$validation_dir/native-bad"; then
    echo "Oversized peg escaped the assembly check" >&2
    exit 1
fi
cp "$validation_dir/native-bad/mechanism.json" 03-khana/oversized-control.json

# Compare the two inherited wall flags with the same inspection on the original.
for design in r08 deeper; do
    if TOPPER_FDM_CONTROL="$design" "$khana" run 03-khana/printability.py; then
        echo "Expected wall findings changed; review before replacing the record" >&2
        exit 1
    fi
    for part in base post; do
        cp "$validation_dir/$design-printability/$part-printability.json" "03-khana/$design-$part-fdm.json"
    done
done
"$cq" verify_diagnostics.py
"$cq" compare.py
