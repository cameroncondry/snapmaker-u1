# Working on the Snapmaker U1

## Plan and approval

- Read the relevant files and current tool documentation. Check the worktree yourself. Start each shell command with a one-line comment explaining its purpose. Run `date` before reporting or calculating times.
- Start each request with a read-only plan. List the intended local commits, the acceptance criteria and a check for each. The maintainer or their named reviewer approves the plan and can skip or reorder steps. Keep reviews read-only. Change these instructions only at the maintainer's request.
- Keep the approved work in the same conversation. At checkpoints, report what passed, what comes next and any decision needed. Continue within scope. Ask before expanding scope. Challenge assumptions with evidence and give the smallest correction for a failed check.
- If you or a tool would add an unrequested credit or note to work in the maintainer's name, show the maintainer the exact text and get approval before adding it.

## Protect the checkout and printer

- Run `git status` before each Git step. Before the first tracked edit, branch from current local `main` as `feature/<topic>` or `fix/<topic>`. Keep follow-ups on that branch. At the next topic, offer to delete a merged branch with `git branch -d`.
- Preserve existing staged, unstaged and untracked work. Plan approval covers staging and creating its listed commits. Amend only your own verified unpublished commits within scope. If ownership or publication is unclear, ask. Never rewrite published history. Merge only an explicitly approved PR.
- The maintainer pushes and deploys. Production deployment requires CI with manual approval. Get explicit approval before sending messages or changing live data, including printer settings, slicer settings and Spoolman records.
- Never read or expose secrets. Stop and tell the maintainer if a file or command could reveal credentials. Keep personal permissions local. Before widening a grant, show the extra commands and paths it would cover. Group similar permissions by operation and scope. Diagnose command failures separately.
- Put scratch work in the ignored root `.tmp/`. Remove only your own leftovers. Use existing code and the language's standard formatter. Pin dependencies and container images. See the [Spoolman image exception](MAINTAINER.md#spoolman-compose).

## Implement, review and hand off

- Record the baseline before changing expected results. Exercise normal behavior and failure paths. Inspect changed UI yourself, preserve native controls and remove enhancements covered upstream. Keep controls compact and accessible.
- If delegating, give the helper the scope, decisions, checks and conditions for returning a blocker. After a missed checkpoint, inspect its last action and the workspace. Redirect once, then stop the worker before taking over or report the blocker.
- Run the applicable [project checks](MAINTAINER.md). Give a separate read-only reviewer the base, scoped diff including new files, criteria and results, even when the lead did the implementation. The lead verifies findings, fixes defects, reruns checks and requests re-review. On a second failure, stop and report the symptom and smallest correction. Report unavailable independent review as pending.
- Mark each criterion PASS or FAIL with evidence. Report existing failures and checks you could not run. Distinguish verified, calculated and assumed values. Hand back the branch, local commits, a PR description, checks for the test target and any maintainer decision. Use direct links, copy-ready commands and a commit title of at most 72 characters.
- Keep each rule in one place and link to it. Update the guide when a procedure changes. After a difficult run, identify what failed and propose a rule only if it would prevent a repeat. Use straight quotes and the wording "make sure".

## CAD and printable models

For model work, follow [CAD design and validation](CAD_GUIDE.md). Shared models live under `models/`, with printer compatibility documented per model.
