# Implementation report

Date: 2026-12-26.

This cycle followed the master prompt's own constraint: do not start with the npm CLI or a full directory rewrite. First assess the kit, then make `/deliver` and skill integration usable.

## What was changed

### Stage 0
- Restored the original kit from `D:\harness-kit.zip` into the empty workspace.
- Inspected every original file, installed upstream skills, Cursor hook docs, and current GitHub HEADs for the five skill sources.
- Wrote `docs/ASSESSMENT.md` and `docs/MIGRATION_PLAN.md`.

### Stage 1
- `/deliver` now has a T0 path that does not require specs or tickets.
- T1/T2 keep G1/G3, and T2 keeps G2 plus security review.
- Default review is only `ponytail-review`.
- `implementer` and `verifier` accept a T0 brief.
- `/new-project` records finding labels and a command baseline.
- Specs and tickets are committed before worktrees.
- Default branch is read from project instructions instead of assuming `main`.
- Installer backs up differing files, supports dry-run, and detects `python` or `python3`.

### Stage 2
- Added `integrations/skills/sources.yaml`, `lock.yaml`, and `capabilities.yaml`.
- Pinned the five upstream sources to the commits currently at GitHub HEAD and in `~/.agents/.skill-lock.json`.
- Stopped installing Matt Pocock `implement`.
- Documented fallbacks when a skill file is missing.

### Guard
- Reworked `hooks/guard.py` while keeping the Cursor JSON contract.
- Added unit tests.

## Why it was changed

The original T0 path could not run: it skipped tickets, then `implementer` required them. Review ran two full skills. Skills were unpinned. The installer overwrote user files. The guard both missed dangerous commands and blocked harmless commit messages.

## Existing functionality preserved

- `/deliver` remains the only development orchestrator.
- `/new-project` remains onboarding.
- The three agents remain. No specialist agents were added.
- G1, G2, and G3 remain human gates.
- `engineering/` layout remains.
- Cursor hook events remain `beforeShellExecution` and `beforeReadFile`.
- Upstream skills are still installed from their own repositories.
- Historical docs `ASSESSMENT_EXISTING_HARNESS.md`, `UPGRADE_ARCHITECTURE.md`, and `UPGRADE_PLAN.md` were kept.

## New capabilities

- T0 brief template and fallbacks file
- Skill registry, lockfile, and capability ownership map
- Safer Python installer behind `install.sh`
- Automated tests

## Removed duplication

- `implement` is no longer installed by default.
- `/deliver` no longer runs `ponytail-review` and `code-review` as two complete reviews.
- Superpowers TDD and debugging skills remain unselected because they overlap `tdd` and `diagnosing-bugs`.

## Files modified or added

Modified:
- `README.md`
- `install.sh`
- `hooks/guard.py`
- `skills/deliver/SKILL.md`
- `skills/new-project/SKILL.md`
- `skills/new-project/templates/AGENTS.md`
- `agents/implementer.md`
- `agents/verifier.md`
- `agents/security-reviewer.md`

Added:
- `AGENTS.md`
- `CHANGELOG.md`
- `docs/ASSESSMENT.md`
- `docs/MIGRATION_PLAN.md`
- `docs/SKILL_INTEGRATION.md`
- `docs/IMPLEMENTATION_REPORT.md`
- `integrations/skills/sources.yaml`
- `integrations/skills/lock.yaml`
- `integrations/skills/capabilities.yaml`
- `scripts/harness_install.py`
- `skills/deliver/fallbacks.md`
- `skills/new-project/templates/t0-brief.md`
- `tests/unit/test_guard.py`
- `tests/unit/test_install.py`
- `tests/unit/test_kit_consistency.py`

`hooks/hooks.json` is unchanged.

## Commands executed and actual results

Baseline, before edits:

| Command | Result |
| --- | --- |
| `bash -n install.sh` | exit 0 |
| `python -m py_compile hooks/guard.py` | exit 0 |
| `python -m pytest -q` | exit 5, no tests ran |
| original guard probes | quoted `main` allowed; commit messages mentioning `drop table` or `.env` denied; several destructive commands allowed |

After edits:

| Command | Result |
| --- | --- |
| `python -m py_compile hooks/guard.py` | exit 0 |
| `bash -n install.sh` | exit 0 |
| `python -m unittest discover -s tests -v` | **30 tests, OK**, exit 0 |
| `python scripts/harness_install.py --dry-run --skip-skills --home %TEMP%\harness-kit-dry-home` | exit 0, printed planned writes, wrote nothing to that home |

Not executed:
- `./install.sh` against the real user home
- a live pinned `npx skills add`
- `/deliver` or `/new-project` inside the desktop app
- Claude Code or Codex adapter runs
- npm package publish checks
- benchmarks

## Security findings

The guard is still not a security boundary.

Improvements covered by tests: force push, quoted `main`, `--all`, API merge, destructive SQL, `DELETE FROM` ask, `rm -r -f /`, `rm -rf /*`, `rm -rf .git`, secret file reads, deploy/publish ask, base64-to-shell ask, `printenv` ask, hook-file rewrite deny, commit-message false positives allowed.

Remaining gaps:
- File-edit tools are still not hooked. Cursor `preToolUse` can deny writes, but `"ask"` is not enforced there. That adapter work was deferred.
- A determined agent can still bypass pattern checks.
- Repo `hooks/hooks.json` still invokes `python3`. The installer rewrites the command to the detected interpreter when merging into the user hook file.
- Production safety still depends on branch protection, credential hygiene, and CI.

## Adapter compatibility

| Environment | Status |
| --- | --- |
| Cursor / Grok Build | Current target. Skills, agents, and the two existing hook events are what this kit installs. Not re-verified by an in-app workflow run. |
| Claude Code | Not implemented. Official docs use different hook events and config locations. |
| Codex | Not implemented. Official docs use `.agents/skills`, `.codex/hooks.json`, and a different agent/config model. |

No unsupported capability is advertised as done.

## Remaining limitations

- No npm CLI, `doctor`, rollback, or uninstall.
- No ownership manifest with SHA-256 for updates.
- Installer conflict handling backs up and replaces; it does not stop and ask when a managed file was edited.
- Guided / Standard / Expert modes are named in `/deliver` only as a rule that they must not weaken gates. There is no preference file yet.
- Workflow behaviour is still instruction-following. Unit tests lock file contracts and guard decisions; they do not prove a model run.
- `skills@1.12.2` declares Node `>=22.20.0`. This machine has Node 22.14.0.
- This folder is still not a git repository.

## Recommended next work

1. Run `/new-project` and a T0 plus T1 `/deliver` in the desktop app on a throwaway repo.
2. Install into a disposable home and confirm pinned skill SHAs.
3. Add installer conflict-stop, rollback, and uninstall.
4. Then build the npm CLI around this installer, not the other way round.
5. Implement Claude Code and Codex adapters only after checking native output against current docs.
6. Add `preToolUse` deny rules for writes to hook files if in-app testing shows that event is available.
