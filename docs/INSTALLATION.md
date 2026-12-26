# Installation

## What gets written

For the current Cursor / Grok Build target, the installer writes:

- kit skills under `<home>/.agents/skills/`
- agents under `<home>/.cursor/agents/`
- `guard.py` under `<home>/.cursor/hooks/`
- merged hook registration in `<home>/.cursor/hooks.json`
- ownership state under `<home>/.harness-kit/`

`<home>` defaults to the current user profile. That default is for a human-run product install. It is not a test destination.

## Commands

```bash
python scripts/harness_install.py --dry-run
python scripts/harness_install.py --skip-skills
python scripts/harness_install.py --rollback
python scripts/harness_install.py --uninstall
python scripts/harness_install.py --accept-restricted diagnosing-bugs
node bin/gate-keel.js init --dry-run
node bin/gate-keel.js init --skip-skills --home <profile_path>
```

Default skill installation includes only Approved skills. Restricted skills stay excluded unless the human names each skill with `--accept-restricted <skill>` after reviewing `docs/SECURITY_STATUS.md`.

The installer displays the skill name, source repository, pinned commit, security findings, review status, and installation implication before installation. `--include-restricted` is rejected as blanket approval. `--yes` does not accept Restricted skills.

Fetched skills keep their upstream licenses. The installer does not relicense them. See `THIRD_PARTY_NOTICES.md`. Review the install before relying on it.

`install.sh` finds `python3` or `python` and then runs the same installer.

## Safety

- Conflicts stop the install. User-owned files are never overwritten.
- Modified managed files stop unless `--approve-conflicts` is given after review.
- `--yes` does not overwrite user-owned files.
- `--force` is rejected.
- Uninstall removes unchanged managed files only. It never recursively deletes the home.
- Rollback restores files recorded in the install journal. It does not recover a deleted user profile.
- Skill removal needs `--remove-skills --yes`.

## Disposable installs

Create a sandbox first:

```bash
python scripts/sandbox_manager.py create
python scripts/harness_install.py --home <profile_path> --skip-skills
python scripts/sandbox_manager.py cleanup --id <sandbox-id>
```

Do not clean a test home with `Remove-Item -Recurse -Force`.

## Current validation status

Installer dry-run, install, rerun, rollback, and uninstall were executed against a registered sandbox profile on Windows. They were not executed against the real user profile. Linux and macOS installer runs were not executed locally. GitHub Actions have not run.
