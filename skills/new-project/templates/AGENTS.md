# Project instructions

## Stack and commands
- Stack: TODO
- Default branch: TODO
- Install: TODO
- Test: TODO
- Lint / type-check: TODO
- Run locally: TODO

## Engineering rules
- Read existing code before changing it. Do not rewrite working modules without a ticket that says so.
- Stay inside the ticket's scope. Report other problems; do not fix them silently.
- Never touch production data or systems. Never read or print secrets.
- Never merge or deploy. A human does both.
- Report failing or skipped tests as they are. Do not weaken a test to make it pass.
- No AI agent may execute recursive file deletion against an arbitrary user-supplied directory.
- Test cleanup must use a registered sandbox manager. When the target cannot be proven safe, DENY.
- Do not use `$home` or assign to `$HOME` in PowerShell.

## High-risk paths (always tier T2)
- TODO (auth, payments, migrations, CI, infrastructure)

## Where things live
- Requirements: `engineering/requirements/`
- Architecture: `engineering/architecture/`
- Decisions (ADRs): `engineering/decisions/` (use this instead of `docs/adr/`)
- Tickets: `engineering/task-plans/`
- Reviews: `engineering/reviews/`
- Test reports: `engineering/test-reports/`
- Baseline: `engineering/test-reports/baseline.md`
- Current state: `engineering/STATUS.md`
