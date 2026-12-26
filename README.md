# Gate-Keel

The engineering harness for AI coding agents.

[GitHub](https://github.com/more-swapnil/gate-keel) · [Wiki](https://github.com/more-swapnil/gate-keel/wiki) · [Changelog](CHANGELOG.md) · [Security](SECURITY.md)

Gate-Keel keeps one orchestrator, three agents, human approval gates, and pinned upstream skills working together. It does not replace Cursor, Claude Code, Codex, Superpowers, Ponytail, or other proven skills.

**Version:** `1.0.0`  
**Repository:** `more-swapnil/gate-keel`  
**npm package:** `gate-keel` (**unpublished** until a human publishes it)

Do not run `npx harness-kit`. The former public name Harness Kit is retired because it collides with unrelated projects.

## Why Gate-Keel

Coding agents often skip steps: they change code before reading it, mix review with implementation, and claim success without evidence. Gate-Keel gives that work a fixed order:

1. `/new-project` inspects the repository and records verified facts.
2. `/deliver` classifies the change as T0, T1, or T2.
3. Implementation, review, and verification run in that order.
4. A human approves G1, G2, and G3 as required. Agents never merge.

Individual skills do not decide order, risk, or who owns a stage. Gate-Keel names one primary owner per activity and records the pins in `integrations/skills/`.

## Requirements

- Python 3.8 or newer
- Git
- Node.js. The pinned skills CLI (`skills@1.12.2`) declares Node `>=22.20.0`
- Cursor / Grok Build for the current installer target

Claude Code and Codex adapters are not implemented. See `docs/ADAPTER_COMPATIBILITY.md`.

## Install

Preview first. The default install writes to the current user account.

From this repository on Windows:

```powershell
node bin/gate-keel.js init --dry-run
node bin/gate-keel.js init
```

From this repository on macOS, Linux, Git Bash, or WSL:

```bash
./install.sh --dry-run
./install.sh
```

Python installer, same result:

```bash
python scripts/harness_install.py --dry-run
python scripts/harness_install.py
```

After the npm package is published:

```bash
npx gate-keel init --dry-run
npx gate-keel init
```

The installer writes a manifest, stops on conflicts, and can roll back or uninstall managed files. User-owned files are never overwritten. `--force` is rejected. Restart the app after install.

Full steps: [Installation](docs/INSTALLATION.md) and [Getting started](docs/GETTING_STARTED.md). Wiki source is also in `docs/wiki/`.

## Use in a project

1. Open the target repository.
2. Run `/new-project` once. It inspects the repo, records a command baseline, and writes `engineering/` context. It does not change application code.
3. For each change, run `/deliver <what you want>`.

| Tier | Use for | G1 | G2 | G3 |
| --- | --- | --- | --- | --- |
| T0 | Small isolated change | Not required | Not required | Required before merge |
| T1 | Normal feature or bug | Required | Not required | Required |
| T2 | High-risk change | Required | Required | Required |

T0 uses a short brief. It does not create a spec or tickets. T0 stays in the current working tree unless isolation is required.

## What gets installed

| Item | Location |
| --- | --- |
| Kit skills | `~/.agents/skills/` |
| Agents | `~/.cursor/agents/` |
| Guard hook | `~/.cursor/hooks/guard.py` and `~/.cursor/hooks.json` |
| Install state | `~/.harness-kit/` |

Included:

- Onboarding skill: `/new-project`
- Delivery skill: `/deliver`
- Agents: `implementer`, `verifier`, `security-reviewer`
- Safety hook: `hooks/guard.py` (a guardrail, not a security boundary)
- Default upstream skills marked Approved: `tdd`, `verification-before-completion`, `ponytail`

Restricted skills stay pinned and are not installed by default. Each Restricted skill needs its own `--accept-restricted <skill>` after a human reviews `docs/SECURITY_STATUS.md`. `--include-restricted` is not blanket approval.

## CLI

```text
gate-keel init [installer options]
gate-keel rollback [--home <dir>]
gate-keel uninstall [--home <dir>] [--remove-skills --yes]
gate-keel --version
gate-keel --help
```

`init` wraps `scripts/harness_install.py`. It does not replace the installer.

## Security

- Human gates G1, G2, and G3. Agents never self-approve.
- Installer conflict stop, manifest ownership, rollback, and uninstall of managed files only.
- Test cleanup only through `scripts/sandbox_manager.py`.
- Guard pattern checks for common destructive commands. These checks can be bypassed.
- Upstream skills are installed from pinned commits and are not vendored.

A PowerShell `$home` / `$HOME` collision deleted real user-profile directories during earlier development. See `docs/INCIDENT_2026-12-26.md`. Do not use `$home` in PowerShell.

Report vulnerabilities privately. See `SECURITY.md`.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests that need a disposable home use `scripts/sandbox_manager.py`. Do not point tests at the real user profile. See `docs/TEST_SAFETY.md`.

CI is defined in `.github/workflows/ci.yml` for Windows, Ubuntu, and macOS.

## Documentation

| Doc | Purpose |
| --- | --- |
| [Wiki](https://github.com/more-swapnil/gate-keel/wiki) | User-facing guides |
| [Getting started](docs/GETTING_STARTED.md) | First install and first change |
| [Installation](docs/INSTALLATION.md) | Install, rollback, uninstall |
| [Architecture](docs/ARCHITECTURE.md) | Components and workflow |
| [Configuration](docs/CONFIGURATION.md) | Pins, flags, sandbox variables |
| [Security status](docs/SECURITY_STATUS.md) | Approved and Restricted skills |
| [Known limitations](docs/KNOWN_LIMITATIONS.md) | Current gaps |
| [Third-party notices](THIRD_PARTY_NOTICES.md) | Upstream credit and licenses |
| [Changelog](CHANGELOG.md) | Release notes |

## Contributing

See `CONTRIBUTING.md`. Do not vendor upstream skills into this repo.

## License and credit

The maintainer stated that a project copyright `LICENSE` is not required. This repository has no project `LICENSE` file. That is not a public-domain dedication.

Upstream skill licenses are listed in `docs/SKILL_INTEGRATION.md` and `THIRD_PARTY_NOTICES.md`. Trail of Bits skills are CC BY-SA 4.0. Other selected upstream skills are MIT. Those skills are installed from their original repositories.

See also `ACKNOWLEDGEMENTS.md` and `docs/LICENSE_DECISION.md`.

Gate-Keel is independently maintained. External projects keep their original ownership and licenses. Upstream developers do not endorse Gate-Keel unless they expressly say so.
