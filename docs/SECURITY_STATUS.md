# Security status

Date: 2026-12-26.

A Snyk Pass or LOW result is one security signal. It is not complete security approval.

## States

| Status | Meaning |
| --- | --- |
| Approved | Source, content, and risks reviewed; eligible for default use |
| Restricted | Known findings or limitations; explicit acceptance required |
| Unreviewed | Not sufficiently assessed |
| Rejected | Not permitted |

Only **Approved** skills are eligible for default automatic installation.

**Restricted** skills stay pinned. Each Restricted skill installs only after the human names that skill with `--accept-restricted <skill>` and accepts the recorded limitations. `--include-restricted` is not blanket approval. `--yes` cannot bypass this requirement.

**Unreviewed** and **Rejected** skills are not installed.

Restricted skills are not security-cleared.

## Review scope for this pass

Review date: 2026-12-26.

Scope:

- pinned skill source at the lock commit
- skill Markdown and companion files listed below
- earlier Snyk skill-page findings
- whether the skill can change repository state, publish outside the repo, invoke a Restricted skill, or instruct deletion

Out of scope:

- live agent execution of each skill
- a guarantee that an instruction cannot cause unsafe agent behaviour in every runtime

Scanner: Snyk skill pages previously recorded for these pins. Pins were not changed.

## Register

| Skill | Repository | Commit | License | Scanner | Finding identifiers | Review date | Review scope | Mitigations | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| grill-with-docs | mattpocock/skills | `688f28b1fffc493a91d0d92f4a41ec1a8a853194` | MIT | Snyk Pass / LOW | none | 2026-12-26 | `SKILL.md`, `agents/openai.yaml` | Entire skill calls Restricted `grilling`. Default install uses the requirements fallback. | Restricted |
| grilling | mattpocock/skills | same | MIT | Snyk MEDIUM | W011 | 2026-12-26 | skill instructions and earlier Snyk record | Not default. Requirements fallback. Explicit acceptance required. | Restricted |
| domain-modeling | mattpocock/skills | same | MIT | Snyk Pass / LOW | none | 2026-12-26 | `SKILL.md`, `ADR-FORMAT.md`, `GLOSSARY-FORMAT.md`, `agents/openai.yaml` | `ADR-FORMAT.md` instructs deleting a superseded ADR. Not default until that limitation is accepted. | Restricted |
| to-spec | mattpocock/skills | same | MIT | Snyk Pass / LOW | none | 2026-12-26 | `SKILL.md`, `agents/openai.yaml` | Skill publishes to the issue tracker and applies `ready-for-agent`. Kit writes the spec locally with the fallback. | Restricted |
| to-tickets | mattpocock/skills | same | MIT | Snyk MEDIUM | W011 | 2026-12-26 | earlier Snyk record; skill reads issue bodies and comments | Not default. Single-slice plan fallback. | Restricted |
| tdd | mattpocock/skills | same | MIT | Snyk Pass / LOW | none | 2026-12-26 | `SKILL.md`, `tests.md`, `mocking.md`, `agents/openai.yaml` | Confirm test seams with the human. Do not invoke Restricted `code-review` unless the human asks. | Approved |
| diagnosing-bugs | mattpocock/skills | same | MIT | Snyk HIGH / MEDIUM | W007, W011 | 2026-12-26 | `SKILL.md`, `scripts/hitl-loop.template.sh`, earlier Snyk record | Not default. Reproduce-then-hypothesize fallback. No secrets in chat. Findings remain open. | Restricted |
| code-review | mattpocock/skills | same | MIT | Snyk MEDIUM | W011 | 2026-12-26 | earlier Snyk record; skill reads tracker text | Optional and not default. | Restricted |
| codebase-design | mattpocock/skills | same | MIT | Snyk Pass / LOW | none | 2026-12-26 | `SKILL.md`, `DEEPENING.md`, `DESIGN-IT-TWICE.md` | `DEEPENING.md` instructs deleting old unit tests. `DESIGN-IT-TWICE.md` spawns parallel sub-agents. Not default until accepted. | Restricted |
| using-git-worktrees | obra/superpowers | `522986dabe61efd8bee711a6ffe30df679cf6195` | MIT | Snyk CRITICAL | E004 | 2026-12-26 | `SKILL.md` and earlier Snyk record | Not default. Kit worktree policy and current-checkout fallback. No unapproved `.gitignore` commit or fast-forward. Finding remains open. | Restricted |
| verification-before-completion | obra/superpowers | same | MIT | Snyk Pass / LOW | none | 2026-12-26 | `SKILL.md` | Run the proving command and quote output. A regression revert applies only to the unverified local change under test. Never recursive-delete. | Approved |
| ponytail | DietrichGebert/ponytail | `c01848810e995f356b91dfcf5d1d24fa8c5dda67` | MIT | Snyk Pass / LOW | none | 2026-12-26 | `SKILL.md` | Session mode stays subordinate to `/deliver` gates. Do not cut validation, security, or requested work. | Approved |
| ponytail-review | DietrichGebert/ponytail | same | MIT | Snyk MEDIUM | W011 | 2026-12-26 | earlier Snyk record; skill reads PR text | Not default. Harness review fallback. | Restricted |
| i-have-adhd | ayghri/i-have-adhd | `658a9d0ff51e087300d864d8fa3569426337f997` | MIT | Snyk MEDIUM | W013 | 2026-12-26 | earlier Snyk record; skill and install metadata | Not default. Lead with the decision needed. | Restricted |
| differential-review | trailofbits/skills | `c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5` | CC BY-SA 4.0 | Snyk MEDIUM | W011 | 2026-12-26 | earlier Snyk record; skill reads PR diffs and messages | Not default. T2 stops if missing unless the human accepts the restriction. Keep CC BY-SA 4.0. | Restricted |

## Notes

- No selected skill is Rejected.
- No selected skill is Unreviewed after this content pass.
- `using-git-worktrees` and `diagnosing-bugs` stay out of automatic installation. Their findings are unresolved.
- Approved skills still have residual limits recorded above. Approval means the reviewed source, content, and risks are eligible for default use with those mitigations.

## Kit code

Installer, sandbox manager, and guard limitations are unchanged. The guard is not a security boundary. See `SECURITY.md`.

## Legal and attribution status

Security approval is not license approval and not copyright ownership.

- Public distribution remains blocked until a human publishes. See `compliance.yaml` and `docs/RELEASE_CHECKLIST.md`.
- `differential-review` remains CC BY-SA 4.0. Do not describe it as MIT or Apache-2.0.
- Restricted skills stay out of default installation.
- License and attribution checks: `python scripts/compliance_check.py`.
- This register does not claim that Swapnil More owns upstream skills.
