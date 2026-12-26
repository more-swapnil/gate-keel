# Skills and security

## Default install

Only Approved skills are installed by default:

- `tdd`
- `verification-before-completion`
- `ponytail`

Restricted skills stay pinned. Each Restricted skill needs its own `--accept-restricted <skill>` after a human reviews the security register.

## Skill states

| Status | Meaning |
| --- | --- |
| Approved | Eligible for default use |
| Restricted | Explicit acceptance required |
| Unreviewed | Not sufficiently assessed |
| Rejected | Not permitted |

A Snyk Pass is one signal, not complete approval. Restricted skills are not security-cleared.

## Guard

`hooks/guard.py` is a guardrail, not a security boundary. Pattern checks can be bypassed.

## Upstream licenses

Upstream skills are fetched from pinned commits and are not vendored. Trail of Bits `differential-review` remains CC BY-SA 4.0. Other selected skills are MIT. Credit is in `THIRD_PARTY_NOTICES.md`.

The current register is `docs/SECURITY_STATUS.md`.
