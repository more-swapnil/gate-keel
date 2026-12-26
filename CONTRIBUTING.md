# Contributing

Gate-Keel is a Markdown-and-Python engineering harness. See `product_identity.yaml`. Keep changes small and evidence-based.

## Before you change anything

1. Read `AGENTS.md` and `docs/ARCHITECTURE.md`.
2. Stay inside the requested scope.
3. Do not add agents, skills, or adapters unless a ticket says so. The local CLI wraps `scripts/harness_install.py`. Do not invent a second installer.
4. Do not vendor upstream skills. Pins live in `integrations/skills/lock.yaml`.

## Safety

- Do not use `$home` or assign to `$HOME` in PowerShell.
- Do not run recursive deletion against an arbitrary directory.
- Test cleanup must use `python scripts/sandbox_manager.py cleanup --id <sandbox-id>`.
- If a cleanup target cannot be proven safe, DENY.
- Do not use the real user profile as a disposable test destination.
- `--force` and `--yes` never bypass filesystem safety checks.

## Tests

```bash
python -m py_compile hooks/guard.py scripts/harness_install.py scripts/fs_safety.py scripts/sandbox_manager.py scripts/worktree_policy.py scripts/gate_policy.py scripts/compliance_check.py
python scripts/compliance_check.py
python -m unittest discover -s tests -v
```

Report failing or skipped tests as they are. Do not weaken a test to make it pass.

On Windows, use Git Bash for `bash -n install.sh`. A WSL or Store `bash` stub failure is not a product result.

## Pull requests

- Describe the change and the commands you ran.
- Do not merge your own pull request if you are acting as an agent. A human merges.
- Do not publish packages, tags, or GitHub releases from a contribution branch. A human publishes `1.0.0`.

## Contribution rights

See `docs/CONTRIBUTOR_RIGHTS.md` and `DCO`.

Contributors certify the Developer Certificate of Origin 1.1. A sign-off is a statement that the contributor has the right to submit the work. It is not a copyright assignment to Swapnil More.

When Git publishing is later authorized, use:

```bash
git commit -s
```

Do not submit copied code, copied documentation, vendored skills, or employer-confidential material without the right to do so. AI-assisted contributions are reviewed for provenance, not rejected merely because AI was used.

## Licensing

Do not relicense Trail of Bits `differential-review` as MIT or Apache-2.0. Keep MIT notices on the other upstream skills. The maintainer stated that a project copyright `LICENSE` is not required. Keep `THIRD_PARTY_NOTICES.md`.

## No endorsement

Upstream skill authors have not endorsed Gate-Keel. Do not describe integrations as official, endorsed, or certified.
