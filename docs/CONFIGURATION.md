# Configuration

## Project instructions

`/new-project` copies `skills/new-project/templates/AGENTS.md` into a target repo if needed. Fill in verified commands, default branch, and high-risk paths. Do not invent architecture from folder names.

## Skill pins

- Sources: `integrations/skills/sources.yaml`
- Pins: `integrations/skills/lock.yaml`
- Ownership: `integrations/skills/capabilities.yaml`

Update a pin only after reading the upstream skill at the new commit.

## Installer options

| Flag | Meaning |
| --- | --- |
| `--home` | Installation target. Default: current user profile. |
| `--dry-run` | Print planned writes. |
| `--skip-skills` | Install kit files only. |
| `--approve-conflicts` | Replace modified managed files after backup. Never overwrites user-owned files. |
| `--fail-after` | Inject a failure for rollback tests. |
| `--rollback` | Restore the last install journal. |
| `--uninstall` | Remove unchanged managed files. |
| `--remove-skills` | With `--yes`, remove recorded external skills. |
| `--yes` | Confirm skill removal. Does not bypass safety checks. |
| `--force` | Rejected. |
| `--include-restricted` | Rejected as blanket approval. Name each Restricted skill with `--accept-restricted`. |
| `--accept-restricted` | Install one named Restricted skill after explicit human acceptance. Repeat for each skill. |

## Test sandbox

| Variable | Meaning |
| --- | --- |
| `HARNESS_KIT_TEST_ROOT` | Absolute approved sandbox root |
| `CI` / `GITHUB_ACTIONS` | Enables CI temp-root selection |
| `RUNNER_TEMP` / `TMPDIR` | CI temporary directory, verified before use |

Local Windows default root: `D:\HarnessKit-TestSandboxes`.

## Hooks

Committed project hooks use `python ./hooks/guard.py`. Generated user hooks use the detected interpreter and an absolute `guard.py` path.

There is no Guided / Standard / Expert preference file yet.
