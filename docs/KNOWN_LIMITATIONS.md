# Known limitations

- Version `1.0.0` is prepared locally. The npm package is unpublished until a human publishes it. Public `npx gate-keel` is not available yet.
- The maintainer stated that a project copyright `LICENSE` is not required. There is no project `LICENSE` file. Third-party credit remains required. See `docs/LICENSE_DECISION.md`.
- Public name Gate-Keel and local repository name `gate-keel` are approved. See `docs/PRODUCT_IDENTITY.md`.
- The physical directory is still `D:\harness-kit` until the open workspace is closed and the same-volume rename to `D:\gate-keel` is completed.
- Default install includes only Approved skills. Each Restricted skill needs its own `--accept-restricted <skill>`. See `docs/SECURITY_STATUS.md`.
- GitHub repository: https://github.com/more-swapnil/gate-keel. GitHub Actions have not been confirmed from this working tree.
- Desktop `/new-project` and `/deliver` have not been executed end to end in the app.
- Cursor has not been shown to invoke the updated hook.
- Claude Code and Codex adapters are not implemented.
- Guard checks are patterns, not a shell parser.
- `using-git-worktrees` Snyk Critical `E004` remains open. The skill is Restricted, not security-cleared.
- `diagnosing-bugs` Snyk High `W007` and Medium `W011` remain open. The skill is Restricted, not security-cleared.
- `grill-with-docs`, `domain-modeling`, `to-spec`, and `codebase-design` are Restricted after content review, even though their earlier Snyk pages reported Pass / LOW.
- This Windows host previously reported Node `v22.14.0`. `skills@1.12.2` declares Node `>=22.20.0`.
- Windows denied symlink creation, so symlink tests were skipped. Junction tests ran.
- Linux and macOS were not executed locally.
- Installer rollback is kit-file rollback. It is not user-profile recovery.
- The 2026-12-26 profile-deletion incident recovery status is unknown. This repository does not inspect that profile.
