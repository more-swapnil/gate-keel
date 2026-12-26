# Security

## Supported versions

The current version is `1.0.0`. A public npm or GitHub release exists only after a human publishes it.

## Reporting a vulnerability

Report security issues privately to the repository maintainers at https://github.com/more-swapnil/gate-keel. Do not open a public issue that includes exploit details, secret values, or personal data.

Include:

- the affected file or command
- the observed impact
- the environment, without secrets
- whether the issue is in original project code or in an upstream skill

## What this project treats as in scope

- Installer writes, rollback, and uninstall
- Sandbox manager cleanup
- Guard hook decisions
- Accidental secret exposure through kit scripts or docs
- Unsafe recursive deletion

## Known limitations

- `hooks/guard.py` is a guardrail, not a security boundary. Pattern checks can be bypassed.
- Skill status uses Approved, Restricted, Unreviewed, and Rejected. A Snyk Pass is one signal, not complete approval.
- Only Approved skills are eligible for default automatic installation. Each Restricted skill needs its own explicit human acceptance with `--accept-restricted <skill>`.
- `--include-restricted` is not blanket approval for every Restricted skill.
- `using-git-worktrees`, `diagnosing-bugs`, `grilling`, `to-tickets`, `code-review`, `ponytail-review`, `i-have-adhd`, and `differential-review` stay out of default installation while their Restricted status remains.
- See `docs/SECURITY_STATUS.md` for the current register.
- Security scanning, including a Snyk Pass, does not guarantee safety.
- AI-generated suggestions require human review.
- Installation writes files to a user account. Review the installer, hooks, and fetched skills before relying on them.

## Secrets

Never commit `.env`, private keys, or credential files. The guard blocks common secret-file reads. That is not a substitute for keeping production credentials off the machine.

## Incident history

On 2026-12-26 a PowerShell `$home` collision caused recursive deletion in a real user profile. Details: `docs/INCIDENT_2026-12-26.md`. Response steps: `docs/INCIDENT_RESPONSE.md`.
