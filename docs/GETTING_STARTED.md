# Getting started

Gate-Keel is the current public name of this repository. Version `1.0.0` is the local release candidate. The npm package is unpublished until a human publishes it. From this repository, use `node bin/gate-keel.js init`. After publication, use `npx gate-keel init`.

Review the installer and fetched upstream skills before relying on an install. Upstream projects keep their own licenses. See `THIRD_PARTY_NOTICES.md`.

## Prerequisites

- Python 3
- Git
- Node.js for upstream skill installation. `skills@1.12.2` declares Node `>=22.20.0`.
- Cursor / Grok Build for the current installer target

## Install the kit

From this repository:

```bash
./install.sh --dry-run
./install.sh
```

Windows:

```powershell
python scripts/harness_install.py --dry-run
python scripts/harness_install.py
node bin/gate-keel.js init --dry-run
```

After publication:

```bash
npx gate-keel init --dry-run
npx gate-keel init
```

Restart the app after install.

Do not use the real user profile as a test destination. Disposable installs belong in a sandbox created by `scripts/sandbox_manager.py`.

## New project

1. Open the target repository in the app.
2. Run `/new-project`.
3. Review the detected commands and the baseline in `engineering/test-reports/baseline.md`.
4. Approve the onboarding diff before commit.

## Existing project

If `engineering/` already exists, open the repo and run `/deliver <change>`. If T1 or T2 work needs `engineering/` and it is missing, run `/new-project` first.

## First change

Use a small T0 request if you are validating the workflow. T0 still requires human G3 before merge.

Desktop slash-command runs have not been re-verified in this release-preparation cycle. Treat in-app behaviour as unverified until a human runs it.
