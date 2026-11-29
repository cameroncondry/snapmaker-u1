#!/bin/bash
# Fetch the pinned public sources and create two repository-local CAD environments.
set -euo pipefail
cd "$(dirname "$0")/../../.."
work="$PWD/.tmp/skill-trials"
mkdir -p "$work"
export UV_CACHE_DIR="$work/cache" UV_PYTHON_INSTALL_DIR="$work/python"
export UV_PROJECT_ENVIRONMENT="$work/khana-env" PIP_DISABLE_PIP_VERSION_CHECK=1

fetch() {
    local owner="$1" name="$2" revision="$3" dest="$work/$2"
    if test -d "$dest"; then
        test -f "$dest/source-revision" && test "$(cat "$dest/source-revision")" = "$revision" && return
        echo "Existing source has a different or incomplete revision: $dest" >&2
        return 1
    fi
    local staging
    staging="$(mktemp -d "$work/source.XXXXXX")"
    curl --fail --silent --show-error --location "https://codeload.github.com/$owner/$name/tar.gz/$revision" --output "$staging/source.tgz"
    mkdir "$staging/tree"
    tar -xzf "$staging/source.tgz" -C "$staging/tree" --strip-components 1
    echo "$revision" > "$staging/tree/source-revision"
    mv "$staging/tree" "$dest"
    rm "$staging/source.tgz"
    rmdir "$staging"
}

fetch TrillyD13 3d-printing-skill 54e837a8f372833962bdb68e543756d14c85b320
fetch flowful-ai cad-skill ebc80490a67b566b30c4a22407acd9f569650958
fetch cyberchitta cad-khana 99ef3863e92b7c167e43e65f3026e2dd4aac3374
python3.12 -m venv "$work/cq"
"$work/cq/bin/pip" install -q -r models/tote-topper-210/revision-08/requirements.txt uv==0.9.11
"$work/cq/bin/uv" python install 3.13.9 --no-bin
"$work/cq/bin/uv" sync --directory "$work/cad-khana" --frozen --no-dev --python 3.13.9
