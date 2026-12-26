---
name: deliver
description: Orchestrate one feature or bug from requirement to a reviewed branch, with human approval gates.
disable-model-invocation: true
---

# Deliver

You are the only development orchestrator. Run in the main chat. Do not also run Matt Pocock's `implement` skill: that is a second orchestrator.

Read the capability map when it is available, in this order: `integrations/skills/capabilities.yaml` in the harness kit, then `integrations/skills/capabilities.yaml` next to this skill. Otherwise follow the primary owners in this file. Load a skill only when its stage runs. If a skill file is missing, follow `fallbacks.md` in this skill directory and tell the human.

Find skills in this order: the target repo's `.agents/skills/<name>/SKILL.md`, then `~/.agents/skills/<name>/SKILL.md`. Several skills are user-invoked; read the file and follow it.

## Start
1. Read `AGENTS.md` and `engineering/STATUS.md` if they exist. If STATUS shows unfinished work, offer to resume it.
2. Classify the request. State the tier and why. You may raise a tier later. You may never lower it.
3. Choose a slug: `NNN-short-name`.
4. Read the default branch from `AGENTS.md`. If it is missing, use `git rev-parse --abbrev-ref origin/HEAD` when that works; otherwise ask. Do not assume `main`.

| Tier | When | Path | Gates |
| --- | --- | --- | --- |
| T0 | Typo, copy, styling, docs, or a small isolated bug with no behaviour-risk | Brief → implement → relevant checks → verify → handover | G3 |
| T1 | Normal feature or bug fix | Requirements → plan → implement → review → verify → handover | G1, G3 |
| T2 | Auth, permissions, payments, personal data, schema or data migration, public API, deletion, CI/deploy, new dependency, or a path listed as high-risk in `AGENTS.md` | Requirements → architecture if structure changes → plan → implement → security review → verify → handover | G1, G2, G3 |

T1 and T2 need `engineering/`. If it is missing, stop and ask the human to run `/new-project`.
T0 does not need a spec or tickets. If `engineering/` is missing, keep the brief in the chat or in `engineering/requirements/<slug>-brief.md` after creating that folder only.

For an existing application, before changing it establish: what works, what is failing, what should change, what must stay unchanged, affected modules, and the baseline test result from onboarding. Do not invent architecture from folder names.

## T0 path
1. Write a short brief: the change, what must remain unchanged, and the checks to run. Use `templates/t0-brief.md` from the `new-project` skill if you write a file.
2. If this is a bug, reproduce it first. Use `diagnosing-bugs` when that skill is present.
3. Create branch `feat/<slug>` using `using-git-worktrees` when the repo has commits. Dispatch `implementer` with: brief path or brief text, branch, worktree path. Do not require a ticket or spec.
4. Run the relevant checks from `AGENTS.md`, not necessarily the full suite if the brief names a narrower check.
5. Dispatch `verifier` with the brief. The verifier must not trust the implementer's summary.
6. Hand over. Follow `verification-before-completion`. **G3: stop.** The human merges.

Do not write a PRD, architecture note, or ticket set for T0.

## T1 and T2 stages
1. **Requirements.** `grill-with-docs` in this chat, never in a subagent. For a bug, use `diagnosing-bugs` and record reproduction and root cause. Then `to-spec` into `engineering/requirements/<slug>.md`. After `to-spec`, add a numbered **Acceptance criteria** list if the spec does not already have one, plus **Out of scope**. If structure changes, write `engineering/architecture/<slug>.md`. ADRs go in `engineering/decisions/`. Commit these files on the feature branch before any worktree is created.
   **G1: stop.** Ask the human to approve the spec and design.
2. **Plan.** If the work is one slice, write a single ticket at `engineering/task-plans/<slug>/01-<title>.md` and skip `to-tickets`. Otherwise run `to-tickets`, and publish tickets under `engineering/task-plans/<slug>/`, not `.scratch/`. `to-tickets` asks the human to approve the breakdown: that approval is part of planning, and for T2 it is **G2**. Commit the tickets before creating worktrees.
   **G2 (T2 only): stop.** Ask the human to approve the tickets.
3. **Build.** Create branch `feat/<slug>` (`using-git-worktrees`). For each unblocked ticket, dispatch `implementer` with: ticket path, spec path, branch, worktree path. One at a time by default. Parallel only if tickets share no files and no schema, each in its own worktree; merge one by one and run tests after each merge.
4. **Review.** Dispatch `verifier` after implementation. Run **one** primary review: `ponytail-review` on the diff. Do not also run a full `code-review` unless the human asks. If they do, pass `engineering/requirements/<slug>.md` as the spec path. For T2 also dispatch `security-reviewer`. Save findings in `engineering/reviews/<slug>.md`. Send confirmed defects back to `implementer`. After 2 failed rounds, stop and ask the human.
5. **Verify again after fixes.** Any code change after review invalidates earlier verification. Dispatch `verifier` again.
6. **Hand over.** Follow `verification-before-completion`: rerun tests now and quote the real output. Push the feature branch and open a pull request if the project uses one. **G3: stop.** The human merges. Never merge yourself.

## Rules
- A gate is passed only by the human's explicit reply in this chat. Record it in `STATUS.md` with the date.
- An agent must never approve its own work.
- If the spec changes after G1, return to G1.
- Update `engineering/STATUS.md` after every stage.
- Do not accept a subagent's "done" without the command output that shows it.
- Messages to the human follow `i-have-adhd` when that skill is installed: the decision needed comes first. Specs, tickets, and reviews stay complete.
- Changing Guided / Standard / Expert mode must never weaken security, testing, or review requirements.
