# Harness Kit

The engineering harness for AI coding agents.

Harness Kit does not replace Cursor, Claude Code, Codex, Superpowers, Ponytail, or other proven skills. It makes a small set of engineering workflows, agents, and safety checks work together.

This repository is the current working harness. A public npm CLI is planned and is **not** implemented yet.

## What problem it solves

Coding agents skip steps: they change code before reading it, mix review with implementation, and claim success without evidence. Harness Kit keeps one orchestrator (`/deliver`), three agents, human approval gates, and pinned upstream skills.

## Why not just install individual skills?

Individual skills do not decide order, risk, or who owns a stage. Without a harness, `implement`, `tdd`, and two review skills can all run as competing workflows. Harness Kit names one primary owner per activity and records the pins in `integrations/skills/`.

## How it works with existing coding agents

Today the installer targets Cursor / Grok Build:

- skills go to `~/.agents/skills/`
- agents go to `~/.cursor/agents/`
- the guard is registered in `~/.cursor/hooks.json`

Claude Code and Codex adapters are not implemented. Their native config locations differ. Do not copy `.cursor/` files into those tools.

## Install

Needs Node.js, Python 3, and Git. On this project's current skills CLI pin (`skills@1.12.2`), Node `>=22.20.0` is declared by that package.

macOS, Linux, Git Bash, or WSL:

```bash
./install.sh
```

Preview without writing:

```bash
./install.sh --dry-run
```

Windows can also run:

```powershell
python scripts/harness_install.py --dry-run
```

The installer backs up a file before replacing a different copy, leaves identical files unchanged, and merges hooks instead of replacing unrelated hook entries. It installs third-party skills at the commits in `integrations/skills/lock.yaml`.

Restart the app after install.

## Use in a project

1. Open the target repo.
2. Run `/new-project` once. It inspects the repo, records a command baseline, and writes `engineering/` context. It does not change application code.
3. For each change, run `/deliver <what you want>`.

| Tier | Use for | Gates |
| --- | --- | --- |
| T0 | Small isolated change | G3 before merge |
| T1 | Normal feature or bug | G1, G3 |
| T2 | High-risk change | G1, G2, G3, plus security review |

T0 uses a short brief. It does not create a spec or tickets.

## Included capabilities

- Onboarding and discovery: `/new-project`
- Delivery orchestration: `/deliver`
- Agents: `implementer`, `verifier`, `security-reviewer`
- Safety hook: `hooks/guard.py` (a guardrail, not a security boundary)
- Pinned upstream skills listed in `integrations/skills/sources.yaml`

Not included yet: npm CLI, Claude Code adapter, Codex adapter, MCP catalog, benchmarks.

## Limits

- Hooks catch common mistakes. Pattern checks can be bypassed. Use protected default branches, keep production credentials off the machine, and rely on CI.
- User-level agents and hooks do not reach Cloud Agents. Copy them into the repo if you use those.
- Trail of Bits skills are CC BY-SA 4.0. Other selected upstream skills are MIT.
- Desktop-app `/deliver` has not been run end to end in this upgrade.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Contribute

See `docs/ASSESSMENT.md` and `docs/MIGRATION_PLAN.md` for the current upgrade. Do not vendor upstream skills into this repo.
