---
name: new-project
description: Set up a repository to use the engineering harness.
disable-model-invocation: true
---

# New project

Change no application code. Do not overwrite valuable user documentation.

No AI agent may execute recursive file deletion against an arbitrary user-supplied directory. Test cleanup must use the registered sandbox manager. When the target cannot be proven safe, the correct decision is DENY. Do not use `$home` or assign to `$HOME` in PowerShell. Do not use the real user profile as a disposable test destination.

1. Inspect the repo. Record each finding as **verified** (you saw the file or command output), **inferred**, **unknown**, or **conflicting**. Do not invent architecture from folder names.
   Detect, when present: languages, frameworks, runtime versions, package managers, build/test/lint/type-check commands, directory structure, databases, APIs, authentication, deploy config, CI, existing `AGENTS.md`, `CLAUDE.md`, `.cursor/`, `.codex/`, skills, and MCP config. Support monorepos by listing each application module you can verify.
2. If detection cannot tell a new project from an existing one, ask.
3. Copy from this skill's `templates/`: `AGENTS.md` -> repo root (merge if one exists, never overwrite), `issue-tracker.md` and `domain.md` -> `docs/agents/`, `STATUS.md` -> `engineering/`. Copy `t0-brief.md` only when a T0 brief file is needed later.
4. Create `engineering/{requirements,architecture,decisions,task-plans,reviews,test-reports}/` if they do not exist. Leave existing files in place.
5. Fill verified commands and stack into `AGENTS.md`. Put the default branch there. Run each discovered command once. Record failures as the baseline in `engineering/test-reports/baseline.md`. Do not treat a pre-existing failure as caused by later work.
6. For an existing codebase, write `engineering/architecture/overview.md` from verified evidence only. Keep it short.
7. Ask the human about anything you could not verify, including high-risk paths.
8. Show the diff and wait for approval before committing.
