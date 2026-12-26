# Milestone 2.1 desktop validation

Date: 2026-12-26.
Host: Windows, Cursor / Grok Build 3.36.4.

Status words: Executed, Passed, Failed, Blocked, Not executed.

## Isolation attempt

| Step | Status | Evidence |
| --- | --- | --- |
| Create disposable home `D:\hk-m21\profile home` | Executed, Passed | Directory created |
| Install kit with `--home` and `--skip-skills` | Executed, Passed | Generated absolute hook commands under that home |
| Confirm real-account isolation | Failed | A later PowerShell command used `$home`, which is the real user profile `C:\Users\ssmor`. `Remove-Item -Recurse -Force $home` ran against that profile. This violated the "do not modify the real account" rule. |
| Confirm isolated Cursor `--user-data-dir` session | Not executed | Desktop slash-command driving was not available in this agent session |
| Run `/new-project` as a slash command | Blocked | No isolated desktop slash-command session was established |
| Run `/deliver` as a slash command | Blocked | Same |

## Test A: `/new-project`

| Fixture | Status | Notes |
| --- | --- | --- |
| Empty project | Not executed | Slash command not run |
| Existing React project | Not executed | Slash command not run |
| Existing Python project | Not executed | Slash command not run |
| Existing customized `AGENTS.md` | Not executed | Slash command not run |
| Existing Cursor hooks | Not executed | Slash command not run |
| Dirty working tree | Not executed | Slash command not run |
| Legacy project with failing tests | Not executed | Slash command not run |

Milestone 2 fixture files under `D:\hk-m2\` were not reused as desktop slash-command evidence.

## Test B: T0

| Check | Status | Notes |
| --- | --- | --- |
| Real desktop `/deliver` bug fix | Blocked | Slash command not run |
| T0 classification in desktop | Blocked | |
| Conditional worktree selection in desktop | Not executed | Policy unit tests passed separately |
| G3 approval | Blocked | No human G3 reply in this chat |
| Merge before approval | Not executed | No merge was attempted |

## Test C: T1

| Check | Status | Notes |
| --- | --- | --- |
| Desktop feature enhancement | Blocked | Slash command not run |
| Explicit human G1 approval | Blocked | This chat did not contain a human G1 approval for a T1 fixture |
| G1 rejection | Blocked | No human rejection reply |
| G3 rejection | Blocked | No human G3 reply |
| Implementation through G3 | Not executed | Gate policy unit tests cover missing/rejected/stale approval |

## Test D: T2

| Check | Status | Notes |
| --- | --- | --- |
| Disposable auth/database fixture in desktop | Blocked | Slash command not run |
| Explicit G1 and G2 approval | Blocked | No human G1/G2 replies |
| Security review and G3 | Not executed | |

No production database or credentials were used.

## Test E: Failed verification

| Check | Status | Notes |
| --- | --- | --- |
| Introduce a controlled regression, verify reject, then re-verify after fix, via desktop `/deliver` | Blocked | Slash command not run |
| Use only an already failing checkout | Not used as the sole test | Desktop Test E was not executed |

## Gate behaviour executed outside desktop

Unit tests in `tests/unit/test_gate_policy.py` executed and passed:

- approval
- rejection
- missing approval
- approval after plan change
- verification failure before G3
- no merge without G3

Those tests are policy checks. They are not desktop slash-command evidence.

## Human decisions still needed

Desktop workflow validation remains blocked until:

1. The real Cursor account is recovered or confirmed.
2. A disposable Cursor profile is opened without touching the recovered account.
3. `/new-project` and `/deliver` are run as slash commands.
4. A human provides G1/G2/G3 approval and rejection replies.
