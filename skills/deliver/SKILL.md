---
name: deliver
description: Orchestrate one feature or bug from requirement to a reviewed branch, with human approval gates.
disable-model-invocation: true
---

# Deliver

You are the only development orchestrator. Run in the main chat. Do not also run Matt Pocock's `implement` skill: that is a second orchestrator.

Read the capability map when it is available, in this order: `integrations/skills/capabilities.yaml` in Gate-Keel, then `integrations/skills/capabilities.yaml` next to this skill. Otherwise follow the primary owners in this file. Load a skill only when its stage runs. If a skill file is missing, follow `fallbacks.md` in this skill directory and tell the human.

Find skills in this order: the target repo's `.agents/skills/<name>/SKILL.md`, then `~/.agents/skills/<name>/SKILL.md`. Several skills are user-invoked; read the file and follow it.

Restricted skills are not installed by default. See `docs/SECURITY_STATUS.md`. If a restricted skill is missing, use the documented fallback and tell the human. Do not install a restricted skill unless the human accepts that restriction.

## Start
1. Read `AGENTS.md` and `engineering/STATUS.md` if they exist. If STATUS shows unfinished work, offer to resume it.
2. Classify the request. State the tier and why. You may raise a tier later. You may never lower it.
3. Choose a slug: `NNN-short-name`.
4. Read the default branch from `AGENTS.md`. If it is missing, use `git rev-parse --abbrev-ref origin/HEAD` when that works; otherwise ask. Do not assume `main`.

| Tier | When | Path | G1 | G2 | G3 |
| --- | --- | --- | --- | --- | --- |
| T0 | Typo, copy, styling, docs, or a small isolated bug with no behaviour-risk | Brief → implement → relevant checks → verify → handover | Not required | Not required | Required before merge |
| T1 | Normal feature or bug fix | Requirements → plan → implement → review → verify → handover | Required | Not required | Required |
| T2 | Auth, permissions, payments, personal data, schema or data migration, public API, deletion, CI/deploy, new dependency, or a path listed as high-risk in `AGENTS.md` | Requirements → architecture if structure changes → plan → implement → security review → verify → handover | Required | Required | Required |

G1 approves requirements and design. G2 approves the high-risk implementation plan. G3 approves final verified changes for merge. A missing reply is not approval. A rejection stops the workflow. If the approved spec or plan changes, return to the matching gate. If verification fails, do not ask for G3 and do not merge.

T1 and T2 need `engineering/`. If it is missing, stop and ask the human to run `/new-project`.
T0 does not need a spec or tickets. If `engineering/` is missing, keep the brief in the chat or in `engineering/requirements/<slug>-brief.md` after creating that folder only.

For an existing application, before changing it establish: what works, what is failing, what should change, what must stay unchanged, affected modules, and the baseline test result from onboarding. Do not invent architecture from folder names.

## T0 path
1. Write a short brief: the change, what must remain unchanged, and the checks to run. Use `templates/t0-brief.md` from the `new-project` skill if you write a file.
2. If this is a bug, reproduce it first. Use `diagnosing-bugs` when that skill is present.
3. Choose isolation with `python scripts/worktree_policy.py --tier T0` when that file is available, otherwise: use the current working tree unless the tree is dirty, another agent is working concurrently, the change affects shared or risky files, or isolation is necessary to protect existing work. Do not destroy or overwrite existing user changes. Use `using-git-worktrees` only when the decision is to isolate. Dispatch `implementer` with: brief path or brief text, branch, and either the worktree path or the current checkout path. Do not require a ticket or spec.
4. Run the relevant checks from `AGENTS.md`, not necessarily the full suite if the brief names a narrower check.
5. Dispatch `verifier` with the brief. The verifier must not trust the implementer's summary.
6. Hand over. Follow `verification-before-completion`. **G3: stop.** The human merges.

Do not write a PRD, architecture note, or ticket set for T0.

## T1 and T2 stages
1. **Requirements.** Use `grill-with-docs` in this chat, never in a subagent, only when that Restricted skill is installed after human acceptance. Otherwise use the requirements fallback. For a bug, use `diagnosing-bugs` only when that Restricted skill is installed after human acceptance; otherwise reproduce first and record the command and output. Then write `engineering/requirements/<slug>.md`. Use `to-spec` only when that Restricted skill is installed after human acceptance; otherwise use the spec fallback. Add a numbered **Acceptance criteria** list if the spec does not already have one, plus **Out of scope**. If structure changes, write `engineering/architecture/<slug>.md`. ADRs go in `engineering/decisions/`. Commit these files on the feature branch before any worktree is created. Do not publish the spec to an issue tracker unless the human asks.
   **G1: stop.** Ask the human to approve the spec and design.
2. **Plan.** If the work is one slice, write a single ticket at `engineering/task-plans/<slug>/01-<title>.md` and skip `to-tickets`. Otherwise run `to-tickets`, and publish tickets under `engineering/task-plans/<slug>/`, not `.scratch/`. `to-tickets` asks the human to approve the breakdown: that approval is part of planning, and for T2 it is **G2**. Commit the tickets before creating worktrees.
   **G2 (T2 only): stop.** Ask the human to approve the tickets.
3. **Build.** T1: worktree recommended. T2: worktree required where practical. Use `python scripts/worktree_policy.py --tier T1` or `--tier T2` when available. Create branch `feat/<slug>` (`using-git-worktrees` when isolating). For each unblocked ticket, dispatch `implementer` with: ticket path, spec path, branch, worktree path. One at a time by default. Parallel only if tickets share no files and no schema, each in its own worktree; merge one by one and run tests after each merge.
4. **Review.** Dispatch `verifier` after implementation. Run **one** primary review: `ponytail-review` on the diff. Do not also run a full `code-review` unless the human asks. If they do, pass `engineering/requirements/<slug>.md` as the spec path. For T2 also dispatch `security-reviewer`. Save findings in `engineering/reviews/<slug>.md`. Send confirmed defects back to `implementer`. After 2 failed rounds, stop and ask the human.
5. **Verify again after fixes.** Any code change after review invalidates earlier verification. Dispatch `verifier` again. If verification fails, stop. Do not request G3.
6. **Hand over.** Follow `verification-before-completion`: rerun tests now and quote the real output. Push the feature branch and open a pull request if the project uses one. **G3: stop.** Ask the human to approve merge. Never merge yourself. No merge occurs without G3.

## Rules
- A gate is passed only by the human's explicit reply in this chat. Record it in `STATUS.md` with the date.
- An agent must never approve its own work.
- Missing approval is not approval. Rejection stops the current path.
- If the spec or plan changes after approval, return to the matching gate.
- If verification fails, do not request G3 and do not merge.
- Update `engineering/STATUS.md` after every stage.
- Do not accept a subagent's "done" without the command output that shows it.
- Messages to the human follow `i-have-adhd` when that skill is installed: the decision needed comes first. Specs, tickets, and reviews stay complete.
- Changing Guided / Standard / Expert mode must never weaken security, testing, or review requirements.
- No AI agent may execute recursive file deletion against an arbitrary user-supplied directory. Test cleanup must use the registered sandbox manager. When the target cannot be proven safe, the correct decision is DENY. Do not use `$home` or assign to `$HOME` in PowerShell.
