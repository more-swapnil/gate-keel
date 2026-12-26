# Changelog

## 1.0.0 — 2026-12-26

First public product version of Gate-Keel.

### Added
- Public identity Gate-Keel / `gate-keel`, with Harness Kit retired as the public name.
- Single version source in `VERSION`.
- Local `gate-keel` CLI. `init`, `rollback`, and `uninstall` wrap `scripts/harness_install.py`.
- Default install of Approved skills only: `tdd`, `verification-before-completion`, and `ponytail`.
- Restricted skills require `--accept-restricted <skill>`.
- Third-party notices, acknowledgements, Contributor Covenant 2.1 attribution, and DCO 1.1.
- Safety register, sandbox-only test cleanup, and incident records for the 2026-12-26 PowerShell `$home` collision.

### Changed
- Maintainer decision: a project copyright `LICENSE` is not required. No `LICENSE` file is included. This is not a public-domain dedication.
- Upstream skills stay unbundled and keep their own licenses. Trail of Bits `differential-review` remains CC BY-SA 4.0.
- Internal milestone, assessment, and legal-audit drafts were removed from the release tree. Current product docs remain in `docs/`.

### Documentation
- Public README and GitHub wiki guides live in `README.md` and `docs/wiki/`.

### Not published by this preparation
- The npm package remains unpublished until a human runs the publish step.
- GitHub repository: https://github.com/more-swapnil/gate-keel
- Desktop `/new-project` and `/deliver`, live Cursor hook invocation, and GitHub Actions remain unverified in this environment.
