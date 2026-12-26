# Changelog

## Unreleased

### Changed
- `/deliver` now has a usable T0 path: brief, implement, relevant checks, verify, G3. T0 does not create specs or tickets.
- Review has one default owner: `ponytail-review`. `code-review` runs only if the human asks, and then receives the spec path.
- `implementer` and `verifier` accept a T0 brief.
- `/new-project` records verified, inferred, unknown, and conflicting findings, and writes a command baseline.
- `install.sh` detects `python` or `python3`, pins skills, backs up differing files, and supports `--dry-run`.
- `hooks/guard.py` catches more destructive commands and allows common false positives such as commit messages that mention `DROP TABLE`.

### Added
- `docs/ASSESSMENT.md` and `docs/MIGRATION_PLAN.md`
- Skill registry, lockfile, and capability map under `integrations/skills/`
- Unit tests for the guard, installer, and workflow contracts

### Not in this release
- npm CLI, cross-environment adapters, MCP catalog, and benchmarks
