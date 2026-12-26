# Migration plan

Date: 2026-12-26.  
Based on `docs/ASSESSMENT.md`.  
This cycle stabilizes the existing harness and skill integration. It does not create the npm CLI or reorganize the repository into the long-term package layout.

## Principles

- Preserve `/deliver`, `/new-project`, the three agents, and G1/G2/G3.
- Change behaviour in place. Do not discard a working capability because a future directory name exists.
- Do not vendor upstream skills.
- Do not claim tests, adapters, or benchmarks that have not been run.
- Later stages stay documented until the workflow foundation is actually usable.

## What happens to each current component

| Component | Decision | Notes |
| --- | --- | --- |
| `skills/deliver/SKILL.md` | Improve | T0 brief path; primary skill per stage; commit engineering files before worktrees; pass spec path to review |
| `skills/new-project/` | Improve | Discovery labels, baseline, existing-project facts; keep templates |
| `agents/implementer.md` | Improve | Accept a T0 brief or a ticket |
| `agents/verifier.md` | Improve | Accept a T0 brief; separate baseline failures from new failures |
| `agents/security-reviewer.md` | Improve lightly | Default branch from project instructions; keep differential-review |
| `hooks/guard.py` | Improve | Keep the Cursor contract; add tests; reduce bypasses and false positives |
| `hooks/hooks.json` | Keep events | Still Cursor events; document `python3` portability |
| `install.sh` | Improve internals | Backup, pin, detect `python` or `python3`; do not add uninstall in this cycle unless it stays small |
| `README.md` | Update | Describe implemented behaviour only |
| `docs/ASSESSMENT_EXISTING_HARNESS.md` | Keep | Historical |
| `docs/UPGRADE_ARCHITECTURE.md`, `docs/UPGRADE_PLAN.md` | Keep | Earlier proposal; this plan supersedes the order, not the defects |
| Third-party skills | Integrate, do not copy | Registry + lock + capability ownership |

## This cycle

### Stage 0 — Assessment

Done when `docs/ASSESSMENT.md` and this file exist and match the restored kit.

### Stage 1 — Stabilize workflows

Acceptance:

- T0 runs with a short brief, no spec, no tickets, relevant checks, verification, and G3 before merge.
- T1 still uses G1 and G3.
- T2 still uses G1, G2, G3, and `security-reviewer`.
- `implementer` no longer requires a ticket for T0.
- Review has one primary owner.
- `new-project` records verified, inferred, unknown, and conflicting findings, plus a command baseline.
- Existing `engineering/` paths stay valid.

### Stage 2 — Skill integration

Acceptance:

- `integrations/skills/sources.yaml` lists each upstream source, license, selected skills, and install method.
- `integrations/skills/lock.yaml` pins installer version and commits.
- Capability map names one primary skill per activity, supporting skills, fallbacks, and conflicts.
- `install.sh` reads those pins.
- `implement` is not installed by default.
- Missing upstream skills have a written fallback in `/deliver`.

### Guard tests

Acceptance:

- Unit tests cover the probes in the assessment, including legitimate commands that must stay allowed.
- Tests are executed and the command output is recorded.

## Deferred on purpose

| Stage | Why it waits |
| --- | --- |
| Stage 3 npm CLI | Public install needs safe writes, preview, rollback. Building it first would freeze a broken workflow into a product. |
| Stage 4 adapters | Cursor, Claude Code, and Codex need verified native output. Copying Cursor files into other tools would be false compatibility. |
| Stage 5 rules/MCP catalog | Optional MCP and layered rules come after the orchestrator knows which skills it owns. |
| Stage 6 benchmarks | No invented results. Fixtures come after the harness behaviour is stable. |
| Stage 7 public release | Package name, license, and publishing are unvalidated. |

## Compatibility rules during migration

- A repo already onboarded with the current `engineering/` layout must still work with `/deliver`.
- T1/T2 still stop if `engineering/` is missing, and ask for `/new-project`.
- T0 may proceed from a brief even when the change is tiny, but it still must not merge.
- Existing third-party skill names stay the skill IDs. The harness does not rename upstream skills.

## Risks

- Guard changes can block normal work if patterns get broader. Tests must include false-positive cases.
- Pinning `skills@1.12.2` needs Node `>=22.20.0` according to that package. This machine has Node 22.14.0. The installer must report that clearly.
- Workflow quality still depends on the model following Markdown. Unit tests can lock file contracts; they cannot prove a desktop-app run.
