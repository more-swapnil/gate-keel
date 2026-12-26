# Fallbacks when an upstream skill is missing

If a skill file is not found, say so. Do not pretend it was loaded. Then use the matching fallback.

## grill-with-docs missing
Interview in this chat. Ask only the questions that change scope, acceptance, or risk. Record answers in the spec or T0 brief.

## to-spec missing
Write `engineering/requirements/<slug>.md` with: problem, expected behaviour, numbered acceptance criteria, out of scope, test seams.

## to-tickets missing
Write one ticket per vertical slice under `engineering/task-plans/<slug>/`. Include blockers and acceptance criteria.

## diagnosing-bugs missing
Reproduce first. Do not change code until there is a failing signal. Record the command and output.

## tdd missing
Write a failing test for the agreed seam, then the smallest change that passes it.

## ponytail missing
Prefer the smallest change that preserves existing behaviour. Do not add unused abstractions.

## ponytail-review missing
Review the diff against the acceptance criteria and the surrounding callers. Report defects with file evidence.

## using-git-worktrees missing
Create branch `feat/<slug>` in the current checkout if the tree is clean. If it is dirty, stop and ask.

## verification-before-completion missing
Run the proving commands in this turn and quote the real output before claiming success.

## differential-review missing
On T2, stop and tell the human the security skill is not installed. Do not skip T2 security review silently.

## new-project missing
Stop T1/T2 and ask the human to restore the harness onboarding skill.
