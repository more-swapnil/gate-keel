# CLI

The `gate-keel` command wraps the proven Python installer.

```text
gate-keel init [installer options]
gate-keel rollback [--home <dir>]
gate-keel uninstall [--home <dir>] [--remove-skills --yes]
gate-keel --version
gate-keel --help
```

From a clone:

```powershell
node bin/gate-keel.js --version
node bin/gate-keel.js init --dry-run
```

Useful installer options passed through `init`:

| Flag | Meaning |
| --- | --- |
| `--dry-run` | Print planned writes |
| `--skip-skills` | Install kit files only |
| `--home` | Installation target |
| `--accept-restricted <skill>` | Install one named Restricted skill after human acceptance |
| `--rollback` | Prefer `gate-keel rollback` |
| `--uninstall` | Prefer `gate-keel uninstall` |

`--force` is rejected. `--include-restricted` is not blanket approval.

The npm package is unpublished until a human publishes `gate-keel`. Until then, use the repository CLI.
