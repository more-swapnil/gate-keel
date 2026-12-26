# Milestone 2 baseline

Date: 2026-12-26.
Recorded before Milestone 2 installer and hook changes.

## Repository

- Path: `D:\harness-kit`
- Git at inspection: not initialized
- Files present: 33 tracked kit files listed below, plus this baseline after it was written
- Secrets: none found in the kit tree
- Generated files excluded from the baseline commit: `__pycache__/`, `.pytest_cache/`, `*.bak`

### Files at inspection

```text
AGENTS.md
CHANGELOG.md
README.md
install.sh
agents/implementer.md
agents/security-reviewer.md
agents/verifier.md
docs/ASSESSMENT.md
docs/ASSESSMENT_EXISTING_HARNESS.md
docs/IMPLEMENTATION_REPORT.md
docs/MIGRATION_PLAN.md
docs/SKILL_INTEGRATION.md
docs/UPGRADE_ARCHITECTURE.md
docs/UPGRADE_PLAN.md
hooks/guard.py
hooks/hooks.json
integrations/skills/capabilities.yaml
integrations/skills/lock.yaml
integrations/skills/sources.yaml
scripts/harness_install.py
skills/deliver/SKILL.md
skills/deliver/fallbacks.md
skills/new-project/SKILL.md
skills/new-project/templates/*
tests/unit/test_guard.py
tests/unit/test_install.py
tests/unit/test_kit_consistency.py
```

## Tests at baseline

Command: `python -m unittest discover -s tests -v`

Result: 30 tests, OK.

## Environment

| Item | Value |
| --- | --- |
| OS | Windows NT 10.0.26300.0 |
| Shell | Windows PowerShell 5.1 |
| Python | 3.13.7 at `C:\Python313\python.exe` |
| `python3` | Windows Store stub, exit 9009 |
| Node | v22.14.0 |
| npm / npx | 11.11.0 |
| Git | present |
| Cursor / Grok Build | `cursor --version` reported 3.36.4 |
| Claude Code | `~/.claude` exists; `claude` CLI was not on PATH |
| Codex | `~/.codex` missing; Codex CLI not found |
| WSL | only `docker-desktop`, Stopped |
| Linux / macOS hosts | not available on this machine |

Node 22.14.0 is below the `skills@1.12.2` declared engine `>=22.20.0`.

## Installed AI configuration on this account

This is the real user environment. Milestone 2 does not install into it.

- `~/.agents/skills/` contains the harness skill names and the pinned upstream skills.
- `~/.agents/.skill-lock.json` records the same commits as `integrations/skills/lock.yaml` for the selected upstream skills.
- `implement` is still installed on this account from an earlier install.
- Installed `deliver` and `new-project` do **not** match the current kit files. The previous cycle updated the repo and did not reinstall.
- `~/.cursor/hooks/guard.py` exists and is the **old** guard, not the current kit guard.
- `~/.cursor/hooks.json` currently registers Ponytail `sessionStart` and `beforeSubmitPrompt` hooks. It does **not** register the harness `beforeShellExecution` or `beforeReadFile` hooks.
- `~/.cursor/agents/` contains `implementer.md`, `verifier.md`, and `security-reviewer.md`.

## Implications

Desktop slash-command runs of `/deliver` on this account would currently load the old installed skill text, not the Milestone 1 workflow. Workflow validation in this milestone therefore follows the kit files in isolated fixture repositories, and records that gap separately.

User-level hook execution of the harness guard cannot be observed on this account until a safe install registers those hooks. Hook tests in this milestone invoke `guard.py` directly and inspect generated hook config in disposable homes.
