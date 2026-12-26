# Skill integration

Gate-Keel installs original skills from their upstream repositories. It does not copy those skills into this repo, and it does not rewrite them. See `product_identity.yaml`.

## Sources

See `integrations/skills/sources.yaml` for repository, license, selected paths, and conflicts.

See `integrations/skills/lock.yaml` for the skills CLI version and commit pins.

## Ownership

See `integrations/skills/capabilities.yaml`.

Rules:

- `/deliver` is the only development orchestrator.
- Each activity has one primary owner.
- Do not run Matt Pocock's `implement` skill during `/deliver`.
- Default review is `ponytail-review`. `code-review` is optional and human-requested.
- TDD owner is Matt Pocock `tdd`. Superpowers `test-driven-development` is not installed.
- Diagnosis owner is `diagnosing-bugs`. Superpowers `systematic-debugging` is not installed.
- If a skill file is missing, `/deliver` uses `skills/deliver/fallbacks.md` and tells the human.
- Restricted skills remain pinned and are not part of default automatic installation. See `docs/SECURITY_STATUS.md`.
- Each Restricted skill requires its own `--accept-restricted <skill>` after the human accepts that skill's restrictions. `--include-restricted` is not blanket approval.

## Licenses

| Source | License |
| --- | --- |
| mattpocock/skills | MIT |
| obra/superpowers | MIT |
| DietrichGebert/ponytail | MIT |
| ayghri/i-have-adhd | MIT |
| trailofbits/skills | CC BY-SA 4.0 |

Keep Trail of Bits attribution. Do not relicense that skill as MIT or Apache-2.0.

The maintainer stated that a project copyright `LICENSE` is not required. That decision does not change upstream skill licenses. Formal notices: `THIRD_PARTY_NOTICES.md`.

## Updating a pin

1. Read the upstream skill text at the new commit.
2. Check license and overlap.
3. Update `lock.yaml`.
4. Re-run `python -m unittest discover -s tests -v`.
5. Do not float to `latest`.
