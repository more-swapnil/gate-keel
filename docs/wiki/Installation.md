# Installation

## Requirements

- Python 3.8 or newer
- Git
- Node.js. `skills@1.12.2` declares Node `>=22.20.0`
- Cursor / Grok Build

## Preview and install

Windows, from a clone of the repository:

```powershell
node bin/gate-keel.js init --dry-run
node bin/gate-keel.js init
```

macOS, Linux, Git Bash, or WSL:

```bash
./install.sh --dry-run
./install.sh
```

After npm publication:

```bash
npx gate-keel init --dry-run
npx gate-keel init
```

Restart the app after install.

## What the installer writes

- kit skills under `~/.agents/skills/`
- agents under `~/.cursor/agents/`
- `guard.py` under `~/.cursor/hooks/`
- merged hook registration in `~/.cursor/hooks.json`
- ownership state under `~/.harness-kit/`

## Safety

- Preview with `--dry-run`.
- Conflicts stop the install. User-owned files are never overwritten.
- `--force` is rejected.
- Rollback restores files recorded in the install journal. It does not recover a deleted user profile.
- Uninstall removes unchanged managed files only.

Default skill installation includes only Approved skills. Restricted skills need `--accept-restricted <skill>`.

Do not use the real user profile as a test destination. Disposable installs belong in a sandbox created by `scripts/sandbox_manager.py`.
