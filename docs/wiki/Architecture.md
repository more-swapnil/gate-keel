# Architecture

Gate-Keel is a small orchestration layer over existing coding-agent tools.

## Components

| Path | Role |
| --- | --- |
| `skills/deliver/` | Only development orchestrator |
| `skills/new-project/` | Onboarding |
| `agents/` | `implementer`, `verifier`, `security-reviewer` |
| `hooks/guard.py` | Guardrail for shell commands and secret-file reads |
| `scripts/harness_install.py` | Install, rollback, and uninstall |
| `bin/gate-keel.js` | CLI wrapper around the installer |
| `scripts/sandbox_manager.py` | Disposable test profiles |
| `integrations/skills/` | Upstream sources, pins, and capability map |

## Installation versus cleanup

`--home` authorizes writing kit files into a home. It does not authorize recursive deletion of that home.

Only the sandbox manager may recursively clean a registered disposable profile.

## Intentionally absent

- published npm package, until a human publishes `gate-keel`
- Claude Code and Codex adapters
- MCP catalog
- extra agent roles
