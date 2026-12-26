# Gitignore policy

`.gitignore` excludes machine-local, generated, temporary, and sensitive files. It does not hide product source.

## Intentionally excluded

| Class | Examples | Why |
| --- | --- | --- |
| OS files | `.DS_Store`, `Thumbs.db`, `Desktop.ini` | Not product source |
| Editor state | `.idea/`, most of `.vscode/`, swap files | Machine-specific |
| Node install and build output | `node_modules/`, `dist/`, `build/`, npm/pnpm/yarn debug logs | Generated |
| Python caches and venvs | `__pycache__/`, `.venv/`, `.pytest_cache/`, coverage files | Generated |
| Secrets | `.env`, `.env.*` except `.env.example`, `*.pem`, `*.key`, credential files | Must not be committed |
| Logs and installer reports | `*.log`, `uninstall-report.txt` | Local run output |
| Kit runtime state | `.harness-kit/`, sandbox registry, sandbox markers, `hk-sandbox-*/` | Local install or test state |
| Temp files | `tmp/`, `*.bak`, `*.orig` | Disposable |

`.env.example` is not ignored. This repository currently has no `.env.example`. If one is added, inspect it before commit and keep only placeholder values.

## Must remain committed

- `agents/`, `skills/`, `hooks/`, `scripts/`, `install.sh`, `bin/`, `package.json`
- `integrations/skills/lock.yaml`, `sources.yaml`, `capabilities.yaml`
- `tests/` source and scenario notes
- Official `docs/` product, security, incident, and release records
- `.github/workflows/ci.yml`
- `README.md`, `CHANGELOG.md`, `AGENTS.md`, and the public release documents
- `.gitignore` itself

Do not add blanket ignores for `*.md`, `*.yaml`, `*.json`, `*.sh`, or `*.py`.

Canonical `.cursor`, `.claude`, `.codex`, and `.agents` product files are not present in this repository today. If they are added later as intentional source, do not ignore those directories wholesale.

## Already tracked generated files

At the time of this policy, `git ls-files -i -c --exclude-standard` reported no tracked files that the ignore rules would hide. `__pycache__` files exist on disk and are untracked.

If a generated file is committed later, do not untrack it automatically. Propose a reviewed change.

## Validation commands

```bash
git status --short
git check-ignore -v hooks/__pycache__/guard.cpython-313.pyc
git check-ignore -v integrations/skills/lock.yaml
git ls-files -i -c --exclude-standard
```

`git check-ignore` exits 0 when a path is ignored and 1 when it is not.
