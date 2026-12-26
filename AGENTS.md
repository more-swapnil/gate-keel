# Project instructions

## Stack and commands
- Stack: Markdown skills, agents, and docs; Python installer and Cursor hook; YAML skill registry. No npm package yet.
- Install: `./install.sh` or `python scripts/harness_install.py`. Writes to the user account. Preview with `--dry-run`.
- Test: `python -m unittest discover -s tests -v`
- Lint / type-check: none configured
- Run locally: no app server. After install, open a target repo and run `/new-project`.

## Engineering rules
- Read existing code before changing it. Do not rewrite working modules without a ticket that says so.
- Stay inside the ticket's scope. Report other problems; do not fix them silently.
- Never touch production data or systems. Never read or print secrets.
- Never merge or deploy. A human does both.
- Report failing or skipped tests as they are. Do not weaken a test to make it pass.

## High-risk paths (always tier T2)
- `install.sh` and `scripts/harness_install.py`
- `hooks/guard.py` and `hooks/hooks.json`
- `agents/*.md`
- `skills/deliver/SKILL.md` and `skills/new-project/SKILL.md`
- `integrations/skills/lock.yaml`

## Where things live
- Assessment: `docs/ASSESSMENT.md`
- Migration: `docs/MIGRATION_PLAN.md`
- Skill pins: `integrations/skills/`
- Tests: `tests/`
