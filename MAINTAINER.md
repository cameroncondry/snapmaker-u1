# Snapmaker U1 project checks

Run commands from the repository root. Choose the section that matches your change. The [README](README.md) covers installation.

## Agent instructions and Git

```sh
# Validate the shared Claude settings and its import of the project instructions.
jq -e '.permissions == {"defaultMode":"plan","deny":["Bash(git push *)"]}' .claude/settings.json && test "$(cat CLAUDE.md)" = '@AGENTS.md' && test -s AGENTS.md

# Identify the repository rule that excludes scratch files.
git status --short --branch && git check-ignore -v .tmp/probe

# Check the staged change for whitespace errors.
git status --short --branch && git diff --cached --check
```

Open the relative links and check their headings after editing a guide. For discovery, start the agent in this repository. In Claude Code, use `/memory` to inspect loaded instruction files and `/permissions` to inspect the project deny rule.

## Spoolman Compose

```sh
# Validate the Compose file locally without loading .env or service env files.
docker compose --env-file /dev/null -f spoolman/docker-compose.yml config --no-env-resolution --no-interpolate --quiet
```

A zero exit validates the Compose structure. Service startup, database access and printer connectivity require separate tests. The [Compose file](spoolman/docker-compose.yml) currently uses `ghcr.io/donkie/spoolman:latest`. Leave the pin open until the maintainer verifies the deployed image version or digest.

## Klipper spool macros

```sh
# Check that all four tool macros declare spool state and call their original tool.
python3 - <<'PY'
from configparser import ConfigParser
from pathlib import Path

config = ConfigParser(interpolation=None)
config.read_string(Path("config/custom/spoolman_multi_tool.cfg").read_text())
for tool in ("T0", "T1", "T2", "T3"):
    macro = config[f"gcode_macro {tool}"]
    assert "variable_spool_id" in macro, tool
    original = macro["rename_existing"]
    assert f"{original} {{rawparams}}" in macro["gcode"].splitlines(), tool
PY
```

This checks the structure of the [tool wrappers](config/custom/spoolman_multi_tool.cfg). For a macro change, trace the selected and empty spool paths in the diff. Klipper template evaluation, tool motion and spool restoration across a restart need an approved printer test. Record the tool, expected spool ID and observed result for that test.

## Gradient pattern generator

Open the [standalone generator](tools/gradient_pattern_generator.html) in a browser. With both sliders at 100%, default extruders 1 and 3, two layers and a layer height of 0.08 mm, expect pattern `13`, height 0.16 mm and string length 2. Set the layer count to 1 and check that the output still uses two layers. Change a color and inspect the preview. Use the keyboard to reach Copy and compare the pasted text with the pattern. If clipboard access is denied, the button should briefly say "Select and copy".

## CAD models

### FDM review skill

The [canonical skill](skills/fdm-design-review/SKILL.md) serves both agents. Project-local links under `.agents/skills` and `.claude/skills` load it in this checkout. For use in other projects, run the [registration helper](scripts/skills) from the repository root.

```sh
# Register the repo-owned skills for Codex and Claude, leaving existing targets intact.
scripts/skills install

# Check the registered targets against this checkout.
scripts/skills doctor
```

On a Skillshare-managed machine, link this source with `skillshare link "$PWD/skills/fdm-design-review" --name fdm-design-review -g`. Inspect the sync preview before applying workspace-wide changes. A new Codex chat can invoke `$fdm-design-review`, and a new Claude Code session can invoke `/fdm-design-review`.

### Model checks

Follow [CAD design and validation](CAD_GUIDE.md). The [model index](models/README.md) identifies current revisions and their next physical checks. Run each changed model generator with its pinned requirements, inspect its validation report and previews, and check preservation hashes before staging. Record unavailable slicing or physical checks explicitly.

## Slicer profile backups

The JSON files under [profiles](profiles/) are point-in-time copies of local machine, process and filament presets. Run these commands from this repository on the Mac after saving preset edits.

```sh
# Show differences (exit 1 means the saved presets changed).
scripts/slicer-profiles check
# Refresh the selected slicer's snapshot and review the Git diff.
scripts/slicer-profiles sync
# Once Orca becomes primary, select it and sync its separate snapshot.
scripts/slicer-profiles set-primary orca
scripts/slicer-profiles sync
```

SnOrca is initially primary. Each snapshot uses the local default user. System presets come from the slicer installation. Physical printer connections, application preferences, cloud metadata and Sunlu presets are excluded.
