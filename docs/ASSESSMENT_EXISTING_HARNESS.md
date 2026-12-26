# Assessment of the existing harness

Date: 2026-12-26. Scope: the `harness-kit` as delivered. If your copy has changed, send it and this must be redone.

## Verdict
The structure is worth keeping: one orchestrator in the main chat, third-party skills per stage, few subagents,
file-based state. It is **not ready to use as is**. Testing found defects that break the main workflow and can
destroy existing user files. The earlier statement that the installer and hook "passed tests" covered much
less than it suggested: 22 guard cases that the guard was written to pass, and two installs into a home
that had no skills or agents.

## How this was checked
- Read all 13 files. No git history, build system or test suite exists in the kit; its guard test lived outside it.
- Ran the guard against new bypass and false-positive cases.
- Ran the installer against a home that already had same-named files.
- Created a git worktree to see what a subagent can see.
- Read the text of the installed third-party skills and compared it with what the kit assumes.
- **Not checked:** anything inside the Cursor / Grok Build desktop app. No workflow has been run end to end.

## Confirmed defects
| ID | Severity | Defect | Evidence |
| --- | --- | --- | --- |
| D1 | Critical | Installer overwrites existing skills and `guard.py` with no backup | Pre-seeded `deliver`, `tdd`, `guard.py` were all replaced; only the agent got `.bak` |
| D2 | Critical | Uncommitted spec and tickets are invisible in a new worktree, where `implementer` works | `git worktree add` test: spec not present |
| D3 | High | T0 work cannot run: it skips spec and tickets, but `implementer` stops if either is missing | `agents/implementer.md` against the tier table |
| D4 | High | Guard misses quoted `"main"`, `git -C`, `cd repo && git push`, `checkout main && git push`, `--all`, `gh api .../merge`, `rm -r -f /`, `rm -rf /*`, `.git` deletion, `reset --hard`, `clean -fdx`, `.e*`, `printenv`, base64 piped to shell, `docker push`, cloud deletes, `DELETE FROM`, `helm upgrade` | Probe: all returned `allow` |
| D5 | High | Agent can rewrite or delete the guard and its config | `sed -i` on `guard.py` and `rm hooks.json` allowed; file-edit tools are not hooked at all |
| D6 | Medium | Guard blocks harmless work | Denied: two commit messages mentioning `.env` / `drop table`, and a `grep` for `drop table` |
| D7 | Medium | `code-review` looks for specs in `docs/`, `specs/`, `.scratch/`; `deliver` passes no spec path | Skill step 2 |
| D8 | Medium | `to-tickets` always waits for approval, so T1 has a hidden extra gate | "Iterate until the user approves the breakdown" |
| D9 | Medium | `deliver` asks for numbered acceptance criteria; the `to-spec` template has no such section | `to-spec/SKILL.md` |
| D10 | Medium | External skills are unpinned: a re-run installs whatever is latest | `install.sh`; installer itself is `skills@latest` |
| D11 | Low | `implement` is installed but never used; the design document wrongly names it as the build owner | grep of `skills/`, `agents/` |
| D12 | Low | `main` is hard-coded as the default branch | `deliver`, guard, security reviewer |
| D13 | Low | Verification is not clearly repeated after review fixes | `deliver` stages 4 and 5 |

## Component by component
| Component | State | Action |
| --- | --- | --- |
| `skills/deliver` | Partial: one workflow, tiers, gates as instructions only | Keep; add project types; fix D2, D3, D7, D8, D9, D13 |
| `skills/new-project` | Partial: light inspection, no baseline, no refresh | Keep the name; extend into onboarding with discovery |
| `templates/AGENTS.md` | Works as a template | Keep; point to the project profile |
| `templates/issue-tracker.md`, `domain.md` | Useful, but `domain-modeling` text still says `docs/adr/` | Keep; verify behaviour in the app |
| `templates/STATUS.md` | Single shared table | Keep; add type and skills used |
| `agents/implementer` | D3 | Modify: accept a short brief for T0 |
| `agents/verifier` | No pre-existing vs new failure split | Modify: verification matrix |
| `agents/security-reviewer` | Reasonable | Keep; add secret-safe reporting and database checks |
| `hooks/guard.py` | D4, D5, D6 | Rework; keep the Cursor input/output contract |
| `hooks/hooks.json` | Two events only | Extend to write and MCP events |
| `install.sh` | D1, D10; no uninstall, rollback, report or conflict check | Replace internals; keep `./install.sh` as entry point |
| `README.md` | Limits section is accurate; lacks upgrade and uninstall | Extend |
| Third-party skills | All 16 install | Keep; pin; drop `implement` |

## The eight questions
1. **Implemented:** feature/bug flow, three tiers, three gates, three subagents, redirect templates, installer, guard.
2. **Works:** skill installation, merging an existing `hooks.json`, the original 22 guard cases.
3. **Partial:** existing-project support, verification, safety, resume.
4. **Missing:** project types, discovery, baseline, persistent profile, impact analysis, skill registry, upgrade and uninstall, tests.
5. **Conflicts:** D7, D8, D9, the ADR path.
6. **Reuse:** orchestrator pattern, stage-per-skill table, agents, templates, folder layout.
7. **Modify:** `deliver`, `new-project`, agents, guard, installer.
8. **Deprecate:** the `implement` skill in the install list.

## Until the fixes land
- Do not run `install.sh` on a machine that already has skills with these names, or a `~/.cursor/hooks/guard.py`, without copying `~/.agents` and `~/.cursor` first.
- Commit `engineering/` files before the build stage.
- Do not rely on the guard for protection. Use branch protection and keep production credentials off the machine.
