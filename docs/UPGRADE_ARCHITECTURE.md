# Upgrade architecture (proposed, needs approval)

## Principle
Extend the current kit. One entry point (`/deliver`), loading only the workflow it needs. Anything that can be
decided by code is code, so it can be tested; the rest stays as instructions and is checked by scenario runs.

## 1. Classification: two independent choices
**Type** picks the stages. **Tier** (T0, T1, T2, unchanged) picks the gates.

| Type | Stages | Minimum tier |
| --- | --- | --- |
| A Greenfield | requirements, architecture, plan, build, test, security, deliver | T1 |
| B Feature | discovery, requirements + impact, plan, build, regression | T0 |
| C Bug fix | discovery, reproduce, root cause, fix, regression | T0 |
| D Refactor | discovery, behaviour-lock tests, plan, build, behaviour check | T1 |
| E Modernization | discovery, current and target state, migration plan, increments, migration check | T2 |
| F Security | assess, validate, classify, plan, fix, independent review | T2 |
| G Performance | baseline, bottleneck, plan, fix, benchmark, regression | T1, G2 required |

- The orchestrator states type, tier and reason, and asks when unsure.
- Hybrid work takes the union of stages and the highest tier.
- You can override either. An agent can raise a tier, never lower it.
- Risk paths and signals (schema, auth, public API, dependencies, infrastructure) set a tier floor in code.
- Each type is a short file in `skills/deliver/workflows/`, loaded on demand.
- T0: one-paragraph brief, no spec, no tickets, G3 only.

## 2. Gates
G1, G2, G3 keep their meaning. The "Approval" step in types E, F, G is G2.
G1 now covers scope, acceptance criteria, impact matrix, assumptions, risks and compatibility.

New: you approve from your own terminal (`harness approve G1 <slug>`), which records a hash of the approved
file. `/deliver` checks it and returns to the gate if the file changed. The guard denies agents this command and
writes to the approval record. This makes skipping harder. It is still not a security boundary. G3 stays enforced
by Git.

## 3. Roles
| Brief's role | Delivered by |
| --- | --- |
| Orchestrator, Requirements Analyst | Main chat (`/deliver`, `grill-with-docs`) |
| Project Discovery | **New** `agents/project-discovery.md` |
| Planner | `to-tickets` plus `skills/deliver/planning.md` (ticket fields, dependency rules) |
| Implementer, Verifier, Security Reviewer | Existing agents |
| Code Reviewer | `code-review` subagents |
| Architect, Database, Test, Performance, Documentation, UI/UX | Checklists in the workflow files, or an existing skill; agent only if a pilot shows the need |

**Deviation from the brief:** no `agents/planner.md`. `to-tickets` has to question you, and a subagent cannot.
Say so if you want the file anyway.

## 4. Discovery and project context
- `discover.py`: deterministic manifest and command detection, each finding with its file as evidence.
- `project-discovery` agent: purpose, modules, data flows, baseline. Labels each claim verified, inferred, unknown or conflicting. Changes no application code.
- Outputs in the target repo: `docs/PROJECT_DISCOVERY.md`, `engineering/project-profile/project.yaml`, `engineering/test-reports/baseline.md`.
- `project.yaml` records stack, commands, default branch, risk paths, manifest hashes and last verified commit. On each run, changed hashes trigger re-verification. The repository always wins over the profile.
- Baseline commands run project code. For an unfamiliar repo the agent asks first.

**Folders:** keep the existing ones; add `project-profile/`. The brief's `planning` = `task-plans`,
`testing` = `test-reports`, `security` = `reviews`, `status` = `STATUS.md`; risks live in the requirement file.
Profile details go in `project.yaml` and `architecture/overview.md`, not five overlapping files.

## 5. Skills
`registry.json` is the single source: name, source, commit, licence, purpose, trigger, stage, dependencies,
compatibility, trust level. The installer reads it; `docs/SKILL_REGISTRY.md` is generated from it.
Selection is a table per workflow and technical domain, recorded in the requirement file. Other installed
skills may be proposed, and used only after you agree. Pinning uses `repo#commit`, tested with `skills@1.12.2`.

## 6. Safety
- Guard parses commands into parts and arguments instead of matching the raw line. Quoted text in commit messages and searches no longer triggers it.
- Obfuscation it cannot read (`eval`, decode or download piped to a shell) asks you.
- Write and MCP events are hooked; harness files and approvals are protected.
- Cursor's `preToolUse` does not enforce `ask`, so write protection is allow or deny.
- Layer 3 (branch protection, CI, least privilege, no production access) is documented as the real control.

## 7. Verification, parallel work, installation
- Verifier matrix: passed, failed, not executed, blocked; pre-existing vs new, against the baseline. A required check not run means not done. Re-run after any fix.
- Sequential by default. `plan_check.py` rejects cycles and missing dependencies, and allows parallel work only when tickets share no files or database objects. Merge in dependency order and test after each.
- Spec and tickets are committed on the feature branch before any worktree is made.
- `harness.py` (behind `install.sh`): manifest, dry run, conflict stop, timestamped backup, idempotent upgrade, rollback, uninstall, report.

## 8. Testing and what it cannot prove
Python `unittest`, no dependencies, since the kit has no test framework. Covers guard, installer, plan checks,
tier floors, discovery on Node and Python fixtures, and file consistency.
Type suggestion, requirement questioning and gate behaviour are model behaviour. They go in `evals/` as scenarios
you run in the desktop app. Unit tests cannot prove them.
