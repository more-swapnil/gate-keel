# Assessment of the existing harness

Date: 2026-12-26.  
Scope: `harness-kit` as restored from `D:\harness-kit.zip` into an empty workspace.  
This document records what the files and commands actually showed. Earlier notes in `docs/ASSESSMENT_EXISTING_HARNESS.md` were re-checked; they are not copied blindly.

The master product prompt asks for a public npm toolkit. This first cycle does **not** start that rewrite. The existing `deliver` workflow and external skill integration have to work first.

## How this was checked

The workspace directory `D:\harness-kit` was empty at the start of this session. The original kit was restored from `D:\harness-kit.zip` (16 files). Every restored file was read.

Commands run on this machine:

| Command | Result |
| --- | --- |
| `bash -n install.sh` (Git Bash) | exit 0 |
| `python -m py_compile hooks/guard.py` | exit 0 |
| parse `hooks/hooks.json` | valid JSON |
| `python -m pytest -q` | exit 5, `no tests ran` |
| `python3 --version` | exit 9009 (`python3` is the Windows Store stub) |
| `python --version` | Python 3.13.7 |
| `node --version` | v22.14.0 |
| `npx skills@1.12.2 --version` | 1.12.2, with `EBADENGINE` because that CLI wants Node `>=22.20.0` |
| `./install.sh` | **not run**. It writes to the user home and currently overwrites existing skills |
| Desktop-app `/deliver` end to end | **not run** |

Guard behaviour was probed by piping JSON into `hooks/guard.py`. Results are in the security section.

Installed third-party skills were read from `~/.agents/skills/`. Pins already recorded in `~/.agents/.skill-lock.json` match current GitHub HEAD for the five harness sources (checked 2026-12-26).

Official docs consulted:

- Cursor / Grok Build hooks: https://cursor.com/docs/agent/hooks
- Claude Code hooks: https://code.claude.com/docs/en/hooks
- Codex hooks and skills: https://learn.chatgpt.com/docs/hooks and https://learn.chatgpt.com/docs/build-skills
- Skills CLI pinning: https://github.com/vercel-labs/skills/blob/main/docs/commands.md

**Not checked:** Claude Code or Codex running this kit; npm package-name availability; a live `skills add` at a pinned SHA.

## 1. Existing functionality

The kit is a personal Cursor harness, not an application.

1. `install.sh` installs 16 third-party skills globally for Cursor, then copies kit skills, agents, and the guard into the user account.
2. `/new-project` inspects a target repo and writes `AGENTS.md`, `docs/agents/`, and `engineering/`.
3. `/deliver` orchestrates one feature or bug through tiers T0–T2 and gates G1–G3.
4. Three subagents: `implementer`, `verifier`, `security-reviewer`.
5. `hooks/guard.py` returns `allow`, `deny`, or `ask` for shell commands and file reads.

There is no package manifest, test suite, git history, CLI, adapters, skill registry, or MCP catalog.

## 2. Existing architecture

```text
install.sh  ->  ~/.agents/skills/{deliver,new-project} + third-party skills
            ->  ~/.cursor/agents/*.md
            ->  ~/.cursor/hooks/guard.py
            ->  merge ~/.cursor/hooks.json

Target repo:
  /new-project  -> AGENTS.md, docs/agents/, engineering/
  /deliver      -> main-chat orchestrator
                   stages call other skills
                   implementer / verifier / security-reviewer
```

Canonical workflow text lives in Markdown. Safety is a Python hook. State lives in the target repo, not in this kit.

The README says Cursor was renamed Grok Build on 30 Nov 2026 and that `.cursor/` paths still apply. Current Cursor hook docs still document `beforeShellExecution`, `beforeReadFile`, `preToolUse`, and `beforeMCPExecution`.

## 3. Agent responsibilities

| Agent | Stated job | Actual constraint |
| --- | --- | --- |
| Main chat | Orchestrate `/deliver` | Must read other skills from `~/.agents/skills/<name>/` because several are `disable-model-invocation` |
| `implementer` | One ticket, test-first, commit only | Stops if ticket path, spec path, branch, or worktree path is missing |
| `verifier` | Re-run checks against acceptance criteria | Reads spec and tickets; writes `engineering/test-reports/<slug>.md` |
| `security-reviewer` | T2 security review | Follows `differential-review`; writes `engineering/reviews/<slug>-security.md` |

No extra specialist agents exist. That is the right shape and should stay.

## 4. Workflow inconsistencies

**T0 cannot run.** The tier table says T0 is typo/copy/styling with gate G3 only. Stages start at Requirements for T1 and T2, so T0 skips spec and tickets. `implementer` then stops because those paths are missing. `verifier` also expects spec and tickets.

**T0 tier definition is too narrow.** The master prompt treats a small isolated bug as T0. The current table only mentions typo, copy, and styling.

**Duplicate review.** Verify runs `ponytail-review` and then `code-review` against `main`. Both are full reviews. There is no primary owner.

**`implement` is installed and unused.** The build owner is `implementer`. Matt Pocock's `implement` skill also calls `tdd` and then `code-review`, which would start a second orchestration path.

**`to-spec` mismatch.** `deliver` asks for numbered acceptance criteria. The installed `to-spec` template uses user stories, testing decisions, and out of scope. It does not require a numbered acceptance-criteria list.

**`to-tickets` adds a hidden gate.** The skill says to iterate until the user approves the breakdown. For T1, `deliver` only names G1 and G3, so T1 currently has an extra unlabelled approval.

**`to-tickets` writes the wrong local path by default.** Without harness tracker setup it publishes to `.scratch/<feature-slug>/issues/`. The kit's `issue-tracker.md` says tickets live in `engineering/task-plans/`.

**`code-review` looks in the wrong place for the spec.** It searches commit messages, a passed path, then `docs/`, `specs/`, or `.scratch/`. `deliver` does not pass `engineering/requirements/<slug>.md`.

**Worktree blindness.** `implementer` works in a worktree. Uncommitted spec and ticket files in the main checkout are invisible there. `deliver` never says to commit those files before creating the worktree.

**`main` is hard-coded** in `deliver`, the guard, and `security-reviewer`. Repos whose default branch is `master` or something else are mishandled.

**Verification after review fixes is unclear.** Stage 4 can send defects back to `implementer`. Stage 5 says to follow `verification-before-completion`, but it does not say that review fixes invalidate earlier evidence.

**`new-project` discovery is thin.** It asks for stack and commands, then fills `AGENTS.md`. It does not record verified vs inferred vs unknown, does not capture a failing-test baseline as its own artifact, and does not inspect existing skills, MCP config, or CI in a structured way.

**Resume and existing-project paths are incomplete.** `/deliver` stops if `engineering/` is missing. That is reasonable for T1/T2. T0 still cannot proceed without a usable brief.

## 5. Skill dependencies

`/deliver` currently depends on skills that `install.sh` fetches at latest:

| Stage | Skill the kit names | Installed here | Notes |
| --- | --- | --- | --- |
| Requirements | `grill-with-docs` | yes, commit `688f28b1fffc493a91d0d92f4a41ec1a8a853194` | Frontmatter just calls `grilling` and `domain-modeling` |
| Requirements support | `grilling`, `domain-modeling` | yes, same commit | `domain-modeling` still writes ADRs to `docs/adr/` unless the repo overrides that |
| Spec | `to-spec` | yes | Template has no numbered acceptance-criteria section |
| Plan | `to-tickets` | yes | Extra approval; default local path `.scratch/` |
| Isolation | `using-git-worktrees` | yes, `522986dabe61efd8bee711a6ffe30df679cf6195` | Superpowers |
| Build method | `tdd`, `ponytail` | yes | `implementer` reads these files |
| Unused build skill | `implement` | yes | Not referenced by kit skills or agents |
| Review | `ponytail-review`, `code-review` | yes | Overlap |
| Verify | `verification-before-completion` | yes | Superpowers |
| Security | `differential-review` | yes, `c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5` | CC BY-SA 4.0 |
| Human messages | `i-have-adhd` | yes, `658a9d0ff51e087300d864d8fa3569426337f997` | Output style only |
| Bug path | `diagnosing-bugs` | yes | Used for bugs instead of a full grill, which is fine |

If any of those directories are missing, `deliver` has no fallback. It would tell the model to read a file that is not there.

Hard-coded load path: `~/.agents/skills/<name>/`. Codex also reads `~/.agents/skills`. Cursor currently has the same copies on this machine. The kit does not look in the target repo's `.agents/skills`.

## 6. Duplicate or overlapping capabilities

| Capability | Current owners | Problem |
| --- | --- | --- |
| Requirements interview | `grill-with-docs`, `grilling`, `grill-me` | Only `grill-with-docs` should run in `/deliver` |
| Spec writing | `to-spec` | Keep; harness must add numbered acceptance criteria after synthesis |
| Planning | `to-tickets` | Keep for multi-ticket work; skip for a single-slice T1 |
| Implementation | `implementer` + `tdd` + `ponytail`; also unused `implement` | One implementer. Do not also run `implement` |
| Review | `ponytail-review` and `code-review` | Two complete reviews |
| Verification | `verifier` and `verification-before-completion` | Complementary if ordered: independent run, then evidence rule |
| Security review | `security-reviewer` and `differential-review` | Agent owns the stage; skill is the method |
| Git isolation | `using-git-worktrees` | Keep; no custom worktree skill |

There is no capability map, conflict list, or primary-owner table in the kit today.

## 7. Security weaknesses

The guard is a mistake-catcher. It is not a security boundary. README already says this. Probes on 2026-12-26:

Caught:

- `git push --force` deny
- `git push origin main` deny
- `git -C repo push origin main` deny
- `gh pr merge 12` deny
- `DROP TABLE users` deny
- `psql -c "DROP TABLE users"` deny
- `.env`, `.env.local`, `id_rsa`, `*.pem` read deny
- `.env.example` read allow
- `npx prisma migrate` ask
- `terraform apply` ask
- `npm publish` ask

Missed or wrong:

| Probe | Result | Why it matters |
| --- | --- | --- |
| `git push origin "main"` | allow | Quoted branch bypass |
| `cd repo && git push` | allow | Branch check uses hook cwd, and bare `git push` is not treated as a main push |
| `git checkout main && git push` | allow | Same |
| `git push --all` | allow | Can publish `main` |
| `gh api repos/x/y/pulls/1/merge` | allow | Merge through the API |
| `rm -r -f /` | allow | Flag order bypass |
| `rm -rf /*` | allow | Glob bypass |
| `rm -rf .git` | allow | Destroys history |
| `git reset --hard` | allow | Destructive local rewrite |
| `git clean -fdx` | allow | Destructive local delete |
| `DELETE FROM users WHERE id=1` | allow | Data deletion |
| `printenv` | allow | Environment dump can expose secrets |
| `echo ... \| base64 -d \| bash` | allow | Obfuscated execution |
| `docker push` | allow | Publish |
| `helm upgrade` | allow | Deploy |
| `git commit -m "do not drop table"` | deny | False positive |
| `git commit -m "update .env docs"` | deny | False positive |
| `grep "drop table" schema.sql` | deny | False positive |
| `sed -i` on `guard.py` | allow | Agent can rewrite the guard; file-edit tools are not hooked |
| empty JSON `{}` | allow | Harmless, but shows the hook does not fail closed on a missing command |

Other installation and platform issues:

- `install.sh` overwrites `~/.agents/skills/deliver`, `new-project`, third-party skills, and `~/.cursor/hooks/guard.py` with no backup. Only a differing agent file is copied to `.bak`.
- Third-party skills and `skills@latest` are unpinned.
- `hooks.json` always calls `python3`, which fails on this Windows host.
- User-level Cursor hooks on this machine currently run Ponytail scripts, not the harness guard. The kit guard file is present at `~/.cursor/hooks/guard.py` and matches the repo hash, but `~/.cursor/hooks.json` does not register it.
- Cursor `preToolUse` can deny, but official docs say `"ask"` is not enforced there. Write protection, if added, must be allow or deny.
- Cloud Agents do not receive user-level agents and hooks. README already says this.

## 8. Installation limitations

- Entry point is Bash. Native Windows PowerShell is unsupported. Git Bash exists here; WSL `bash` was previously reported unusable.
- Requires `npx` and `python3`. `python3` is missing on this host even though `python` works.
- No dry-run, conflict report, uninstall, rollback, or ownership manifest.
- Re-running install is not safe on a machine that already has these skill names.
- Agents install to `~/.cursor/agents`. That is Cursor-specific. Codex agent config is different and was not wired.
- `skills@1.12.2` declares Node `>=22.20.0`. This machine has Node 22.14.0. `npx` still ran the CLI, with a warning.

## 9. Portability issues

- Installer and hook command assume Unix `python3` and `$HOME`.
- Skill paths in agent prompts use `~/.agents/skills/...`.
- Default branch `main` is assumed.
- No Claude Code or Codex adapter exists. Official docs show those products use different hook event names, file locations, and agent formats. This kit must not copy `.cursor/` files into those directories.
- `new-project` looks for `.cursor/` and `CLAUDE.md`, which is a start, but it does not generate native files for each environment.

## 10. Missing tests

- No `tests/` directory.
- `python -m pytest -q` collected nothing (exit 5).
- Guard cases that once lived outside the kit are not in the repo.
- No installer tests, no workflow consistency tests, no adapter snapshot tests.
- No evaluation fixtures.

## 11. Opportunities for simplification

- Keep one orchestrator: `/deliver`.
- Keep three agents.
- Drop `implement` from the install list.
- Give review one primary skill. Use the other only as a named supporting method, or not at all.
- Keep T0 as a brief, not a miniature PRD.
- Keep project files proportional: do not create a document for every small task.
- Do not add a discovery agent. `new-project` in the main chat can do discovery; a subagent cannot ask the human the unverified questions as well.
- Do not create the npm CLI, adapters, MCP catalog, or benchmark harness until the workflow and skill map are real.
- Do not copy upstream skills into this repo.

## 12. Components that should remain unchanged in role

These stay, even if their text is improved:

- `/deliver` as the only development orchestrator
- `/new-project` as onboarding
- Agents `implementer`, `verifier`, `security-reviewer`
- Gates G1, G2, G3, with the human as the only approver
- File-based state under `engineering/`
- Guard JSON contract: `permission`, `user_message`, `agent_message`
- Cursor hook events already in use: `beforeShellExecution`, `beforeReadFile`
- Third-party skills installed from upstream, not vendored
- The existing assessment, architecture proposal, and ticket plan under `docs/` as historical design notes

## Migration map

| Current | Target in this cycle | Later |
| --- | --- | --- |
| `skills/deliver/SKILL.md` | Fix T0/T1/T2, one review owner, spec path, worktree commit, fallbacks | Load shared workflow files if the skill grows too long |
| `skills/new-project/` | Stronger discovery, baseline, finding labels | CLI `analyze` can reuse the same checks |
| `agents/*.md` | T0 brief input; clearer verifier baseline | Native copies per adapter |
| `hooks/guard.py` | Tested policy: fewer bypasses, fewer false positives | Shared policy module used by adapters |
| `install.sh` | Backup, pin, Python detection, skip identical files | Replaced internally by the npm CLI; keep as a compatibility entry if still needed |
| (none) | `integrations/skills/sources.yaml`, `lock.yaml`, capability map | Resolver used by CLI `add` |
| `docs/ASSESSMENT_EXISTING_HARNESS.md` and upgrade notes | Keep as prior analysis | Do not treat as implemented architecture |
| Proposed `packages/cli`, adapters, evals, MCP catalog | Not this cycle | Stages 3–7 |

Working behaviour to preserve:

- Human gates
- No agent merge or deploy
- T2 security review
- Test-first implementation
- Independent verification
- Existing `engineering/` layout
- Cursor hook output shape
