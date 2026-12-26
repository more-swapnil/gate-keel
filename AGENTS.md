# Project instructions

Public product name: Gate-Keel. Canonical identity: `product_identity.yaml`. Version source: `VERSION`.

## Stack and commands
- Stack: Markdown skills, agents, and docs; Python installer and Cursor hook; YAML skill registry; Node CLI wrapping the installer.
- Install: `./install.sh`, `python scripts/harness_install.py`, or `node bin/gate-keel.js init`. Writes to the user account. Preview with `--dry-run`.
- Test: `python -m unittest discover -s tests -v`
- Incident: `docs/INCIDENT_2026-12-26.md`
- Test safety: `docs/TEST_SAFETY.md`
- Release checklist: `docs/RELEASE_CHECKLIST.md`
- Version source: `VERSION`
- Security register: `docs/SECURITY_STATUS.md`
- Known limitations: `docs/KNOWN_LIMITATIONS.md`
- Lint / type-check: none configured
- Run locally: no app server. After install, open a target repo and run `/new-project`.

## Engineering rules
- Read existing code before changing it. Do not rewrite working modules without a ticket that says so.
- Stay inside the ticket's scope. Report other problems; do not fix them silently.
- Never touch production data or systems. Never read or print secrets.
- Never merge or deploy. A human does both.
- Report failing or skipped tests as they are. Do not weaken a test to make it pass.
- No AI agent may execute recursive file deletion against an arbitrary user-supplied directory.
- Test cleanup must use the registered sandbox manager (`python scripts/sandbox_manager.py cleanup --id <sandbox-id>`).
- When a cleanup target cannot be proven safe, the correct decision is DENY.
- Do not use `$home` or assign to `$HOME` in PowerShell. PowerShell variable names are case-insensitive and `$HOME` is the real user profile.
- Do not use the real user profile as a disposable installation or test destination.
- `--force` and `--yes` never bypass filesystem safety checks.

## High-risk paths (always tier T2)
- `install.sh` and `scripts/harness_install.py`
- `scripts/sandbox_manager.py` and `scripts/fs_safety.py`
- `hooks/guard.py` and `hooks/hooks.json`
- `agents/*.md`
- `skills/deliver/SKILL.md` and `skills/new-project/SKILL.md`
- `integrations/skills/lock.yaml`

## Where things live
- Architecture: `docs/ARCHITECTURE.md`
- Skill pins: `integrations/skills/`
- Tests: `tests/`
