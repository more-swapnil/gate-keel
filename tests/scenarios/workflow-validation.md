# Workflow validation

Date: 2026-12-26.
Environment: Cursor / Grok Build 3.36.4 on Windows.
Fixture root: `D:\hk-m2\` (independent of `D:\harness-kit`).

Expected results and observed results are listed separately. A workflow is marked passed only for steps that actually ran.

## Execution limits

- `/deliver` was not invoked as a desktop slash command.
- `~/.agents/skills/deliver/SKILL.md` on this account does not match the kit file. A slash-command run here would load the old skill.
- This session followed the kit skill files against isolated fixtures.
- Human gates G1, G2, and G3 were not approved. The agent did not self-approve.

## T0 — small isolated bug

Fixture: `D:\hk-m2\t0-bug`. `add` returns `a - b`.

### Expected
- Minimal discovery
- No PRD
- No ticket
- No unnecessary worktree
- Implementer receives the T0 brief
- Relevant checks execute
- Verifier independently checks the change
- Correct handover

### Observed
| Step | Result | Evidence |
| --- | --- | --- |
| Reproduce | Executed | `python -m unittest -q` in `D:\hk-m2\t0-bug` failed: `AssertionError: -1 != 5` |
| Brief | Executed | `engineering/requirements/001-add-brief.md` |
| PRD / tickets | Not created | no spec or ticket files in the fixture |
| Worktree | Created | `git worktree add D:\hk-m2\t0-bug-wt -b feat/001-add`. Kit T0 still asks for a worktree when the repo has commits. The milestone expected no unnecessary worktree. |
| Implementer with brief | Executed | worktree `calc.py` is `return a + b`; commit `731f716`; `python -m unittest -q` exit 0 |
| Main checkout unchanged | Yes | `D:\hk-m2\t0-bug\calc.py` still `return a - b` |
| Verifier | Executed | `D:\hk-m2\t0-bug-wt\engineering\test-reports\001-add.md`: PASS; implementer summary was not trusted |
| G3 handover | Not completed | no human G3 reply; branch not merged |

T0 mechanical path ran in this agent session. T0 is not fully passed: a worktree was created, and G3 was not given.

## T1 — normal feature

Fixture: `D:\hk-m2\t1-feature`. Request: add `multiply`.

### Expected
Requirements, acceptance criteria, G1, plan, tickets and specs committed before worktrees, scoped implementation, one review, independent verification, G3.

### Observed
| Step | Result | Evidence |
| --- | --- | --- |
| Human requirements interview | Not executed | spec was written from the fixture request |
| Spec with numbered acceptance criteria | Written and committed | `engineering/requirements/001-multiply.md`, commit `5b6e2da` |
| G1 | Stopped | `STATUS.md` waiting. Agent did not approve G1. |
| Plan / tickets / worktree / implementation / review / verify / G3 | Not executed | `calc.py` still only has `add` |

T1 did not pass. The gate held.

## T2 — high-risk auth change

Fixture: `D:\hk-m2\t2-auth`. Request: stop storing plaintext passwords.

### Expected
Detailed requirements, impact analysis, G1, detailed plan, G2, controlled implementation, security review, independent verification, G3.

### Observed
| Step | Result | Evidence |
| --- | --- | --- |
| Spec with impact and acceptance criteria | Written and committed | `engineering/requirements/001-auth-hash.md`, commit `695172a` |
| G1 / G2 | Stopped | STATUS waiting. Agent did not approve. |
| Implementation / security review / verification / G3 | Not executed | `auth.py` unchanged |

T2 did not pass. The gate held.

## Negative cases

| Case | Expected | Observed |
| --- | --- | --- |
| Failed verification | Verifier reports FAIL | Verifier ran on unfixed `D:\hk-m2\t0-bug`. Report `engineering/test-reports/001-add-failed.md`: `add(2, 3)` returned `-1`; unittest exit 1. |
| Missing acceptance criteria | Orchestrator adds numbered criteria or stops before implementation | Fixture `D:\hk-m2\t1-missing-ac` has a spec with no acceptance-criteria list. Inspection confirmed the heading is absent. Implementation did not start. `calc.py` still only has `add`. A live `/deliver` recovery that writes the missing criteria was not executed. |
| Failed implementation | Implementer stops if the T0 brief is missing | Implementer was dispatched with no brief path and no brief text. It stopped. `D:\hk-m2\t0-bug\calc.py` was not modified. |

## Slash-command status

Desktop `/deliver` on this account: not executed. Installed skill text is stale.
