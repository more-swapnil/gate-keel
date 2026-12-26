# Architecture

Gate-Keel is a small orchestration layer over existing coding-agent tools. It is not a replacement for Cursor, Claude Code, or Codex. The CLI wraps the installer.

## Components

| Path | Role |
| --- | --- |
| `skills/deliver/` | Only development orchestrator. Classifies tier, runs stages, stops at human gates. |
| `skills/new-project/` | Onboarding. Inspects a repo and writes `engineering/` context. |
| `agents/` | `implementer`, `verifier`, `security-reviewer`. |
| `hooks/guard.py` | Cursor / Grok Build guardrail for shell commands and secret-file reads. |
| `scripts/harness_install.py` | Install, rollback, and uninstall into a user home. |
| `bin/gate-keel.js` | Local CLI. `init` wraps the Python installer. |
| `scripts/sandbox_manager.py` | Create and clean registered disposable test profiles. |
| `scripts/fs_safety.py` | Canonical path checks used by cleanup and install-home validation. |
| `scripts/worktree_policy.py` | Decide whether T0/T1/T2 should isolate in a worktree. |
| `scripts/gate_policy.py` | Encode G1/G2/G3 requirements. |
| `integrations/skills/` | Upstream sources, commit pins, and one-owner capability map. |

## Workflow

1. `/new-project` records verified repo facts.
2. `/deliver` classifies T0, T1, or T2.
3. T1 and T2 stop for G1. T2 also stops for G2.
4. Implementation, review, and verification run in that order.
5. G3 is required before merge. Agents never merge.

## Installation vs cleanup

`--home` authorizes writing kit files into a home. It does not authorize recursive deletion of that home.

Only the sandbox manager may recursively clean a registered disposable profile.

## What is intentionally absent

- published npm package, until a human publishes `gate-keel`
- Claude Code and Codex adapters
- MCP catalog
- Extra agent roles
