# Test safety

Destructive test operations run only inside a verified sandbox.

## Sandbox root

Local Windows default: `D:\HarnessKit-TestSandboxes`

Override with the absolute path in `HARNESS_KIT_TEST_ROOT`. The manager validates the root before use. A directory is not disposable merely because its name contains `test`, `sandbox`, or `temp`.

In CI, set `HARNESS_KIT_TEST_ROOT` or use the runner temporary directory (`RUNNER_TEMP` / `TMPDIR`) plus `HarnessKit-TestSandboxes`. The manager verifies that location. The real user profile, its ancestors, filesystem roots, operating-system directories, and the repository are rejected.

## Create and clean

```bash
python scripts/sandbox_manager.py validate-root
python scripts/sandbox_manager.py create
python scripts/sandbox_manager.py cleanup --id <sandbox-id>
```

Cleanup accepts a registered sandbox id. It does not accept an arbitrary path. `--force` and `--yes` do not skip checks. The sandbox root itself is never deleted.

## PowerShell names

PowerShell variable names are case-insensitive. `$HOME` is the real user profile.

Do not use or assign:

- `$HOME` / `$home`
- `$PROFILE`
- `$PWD`
- `$HOST`

Use explicit names:

- `$HarnessTestRoot`
- `$HarnessSandboxPath`
- `$HarnessDisposableProfile`

Before any destructive operation, resolve and display the complete path. Do not use raw `Remove-Item -Recurse -Force` as the generic test cleanup mechanism. Route cleanup through the sandbox manager.

## Deny by default

If a cleanup target cannot be proven to be a registered child of the approved sandbox root, with matching ownership metadata and identity marker, the decision is DENY.
