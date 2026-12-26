# Ticket plan (needs approval before any implementation)

Order follows dependencies. Run one at a time. Risk = chance of breaking current use.

| ID | Objective | Depends on | Risk | Accepted when |
| --- | --- | --- | --- | --- |
| T01 | Git baseline, `tests/`, changelog | none | Low | Current 22 guard cases run from `tests/` |
| T02 | Safe installer: conflict stop, backup, dry run, rollback, uninstall, report (D1) | T01 | High | Fresh, upgrade, existing hooks and skills, partial failure and rollback tests pass; no user file lost |
| T03 | `registry.json`, pinned commits and installer version, drop `implement` (D10, D11) | T02 | Medium | Install matches registry commits |
| T04 | Guard rework and write/MCP hooks (D4, D5, D6) | T01 | High | Every D4 and D5 probe stopped or asks; every D6 case allowed |
| T05 | Fix workflow defects (D2, D3, D7, D8, D9, D12, D13) | T01 | Medium | Consistency tests pass; spec visible in worktree |
| T06 | Types A-G, tier floors, workflow files | T05 | Medium | Tier-floor tests pass; one scenario per type plus ambiguous |
| T07 | `discover.py`, discovery agent, onboarding, profile, staleness check | T06 | Medium | Correct commands and evidence on Node and Python fixtures; no application file changed |
| T08 | Existing-project requirements, impact matrix, architecture review triggers | T06, T07 | Low | Scenarios for missing, conflicting, expanded and unapproved requirements |
| T09 | `planning.md`, ticket fields, `plan_check.py` | T06 | Low | Cycles, missing dependencies and shared files rejected |
| T10 | Verification matrix and baseline comparison | T07 | Low | Old and new failures separated in a fixture |
| T11 | `harness approve` / `check` | T04, T05 | Medium | Changed spec fails the check; agent command denied |
| T12 | Skill selection tables and recording | T03, T06 | Low | Every referenced skill is in the registry |
| T13 | The documents listed in the brief | T02-T12 | Low | Commands in docs run as written |
| T14 | Full test run, scenario pack, completion report | T13 | Low | All automated tests pass; unrun scenarios listed as not run |

## Definition of done: what needs you
I can verify T01-T05 and the code parts of the rest in my sandbox. "Workflow works" for each project type needs
runs in your desktop app. The completion report will mark those **not executed** until you run them.

## Decisions for you
1. Approve the design and this order.
2. No `agents/planner.md` (recommended), or add it.
3. Terminal approval command for gates (recommended), or keep chat approval only.
