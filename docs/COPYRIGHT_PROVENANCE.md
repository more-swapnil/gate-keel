# Copyright provenance register

Date: 2026-12-26.

This register records provenance evidence. It is not a legal opinion and not an ownership determination.

Git commit authorship is not treated as copyright ownership. The only Git commit in this repository is `c8c2fa50179fe788fc4dd9adf45deb7118db8217` by Git author `ssmore101 <ssmore101@gmail.com>`. That fact does not establish that Swapnil More owns every file.

`product_identity.yaml` records `copyrightHolder: Swapnil More`. That is a recorded claim, not independent proof.

Most later milestone files are untracked. They have no Git author field.

This audit did not inspect the real user profile.

## Categories

| Category | Meaning |
| --- | --- |
| Original | Independently created for Gate-Keel, subject to ownership attestation |
| Verbatim | Copied third-party material |
| Adapted | Modified or derived third-party material |
| Referenced | Installed or invoked from upstream; not bundled |
| Inspiration | Methodology or ideas without copying protectable expression |
| Unknown | Origin not established |

Compliance values used here: `pending-ownership`, `restricted`, `blocked`, `recorded`.

## Register

| Asset ID | Component | Category | Creator | Repository | Source path | Commit | License | Modifications | Distribution | Copyright owner | Compliance | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GK-ORIG-001 | Installer, sandbox, guard, kit skills, agents, tests, current docs | Original | Unverified. Git author of the baseline commit is `ssmore101`. Later files are untracked. AI assistance was used during development. On 2026-12-26 the maintainer stated that everything is created with AI. | this repository | multiple | baseline `c8c2fa50179fe788fc4dd9adf45deb7118db8217` plus later uncommitted work | none; project LICENSE not required | Original kit text was revised across development | Bundled in this repository | Claim recorded as Swapnil More; legal owner unverified | pending-ownership | `docs/LICENSE_DECISION.md` |
| GK-ORIG-002 | `skills/deliver/fallbacks.md` | Original | Unverified | this repository | `skills/deliver/fallbacks.md` | uncommitted | none; project LICENSE not required | Short Gate-Keel fallbacks; not copies of upstream `SKILL.md` text | Bundled | Unverified | pending-ownership | Compared with pinned upstream `tdd` skill text; fallback wording is independent |
| GK-ADAPT-001 | `CODE_OF_CONDUCT.md` | Adapted | Contributor Covenant 2.1; adapted for this repository | EthicalSource/contributor_covenant | version 2.1 code of conduct | tag `2.1` / `8a3be1350b07f38b53bbc7073f765a48c4c53ce1` | CC-BY-4.0 at tag 2.1 | Enforcement contact, Scope examples, Enforcement Guidelines detail, and some attribution links changed | Bundled | Upstream licensor; not Swapnil More | recorded | Tag `2.1` `LICENSE.md` and README state CC BY 4.0 |
| GK-REF-001 | mattpocock skills | Referenced | Matt Pocock | https://github.com/mattpocock/skills | selected skill paths in `integrations/skills/sources.yaml` | `688f28b1fffc493a91d0d92f4a41ec1a8a853194` | MIT | Not modified by Gate-Keel | Separately installed | Matt Pocock, per upstream LICENSE | recorded | LICENSE fetched at the pinned commit |
| GK-REF-002 | Superpowers skills | Referenced | Jesse Vincent | https://github.com/obra/superpowers | `skills/using-git-worktrees/SKILL.md`, `skills/verification-before-completion/SKILL.md` | `522986dabe61efd8bee711a6ffe30df679cf6195` | MIT | Not modified by Gate-Keel | Separately installed | Jesse Vincent, per upstream LICENSE | recorded | LICENSE fetched at the pinned commit |
| GK-REF-003 | Ponytail skills | Referenced | DietrichGebert, per upstream LICENSE | https://github.com/DietrichGebert/ponytail | `skills/ponytail/SKILL.md`, `skills/ponytail-review/SKILL.md` | `c01848810e995f356b91dfcf5d1d24fa8c5dda67` | MIT | Not modified by Gate-Keel | Separately installed | DietrichGebert, per upstream LICENSE | recorded | LICENSE fetched at the pinned commit |
| GK-REF-004 | i-have-adhd skill | Referenced | Ayoub Ghriss | https://github.com/ayghri/i-have-adhd | `skills/i-have-adhd/SKILL.md` | `658a9d0ff51e087300d864d8fa3569426337f997` | MIT | Not modified by Gate-Keel | Separately installed | Ayoub Ghriss, per upstream LICENSE | recorded | LICENSE fetched at the pinned commit |
| GK-REF-005 | differential-review | Referenced | Trail of Bits | https://github.com/trailofbits/skills | `plugins/differential-review/skills/differential-review/SKILL.md` | `c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5` | CC-BY-SA-4.0 | Not modified by Gate-Keel | Separately installed | Trail of Bits, per upstream README | restricted | LICENSE and README fetched at the pinned commit |
| GK-REF-006 | skills CLI `skills@1.12.2` | Referenced | Vercel, Inc., per LICENSE at tag `v1.12.2` | https://github.com/vercel-labs/skills | npm package `skills` | npm `1.12.2` | MIT | Not bundled | Invoked by installer through `npx` | Vercel, Inc. | recorded | npm metadata and LICENSE at `v1.12.2` |
| GK-REF-007 | GitHub Actions | Referenced | GitHub, Inc. and contributors, per LICENSE files | actions/checkout, actions/setup-python, actions/setup-node | workflow pins in `.github/workflows/ci.yml` | checkout `11bd71901bbe5b1630ceea73d27597364c9af683`; setup-python `0b93645e9fea7318ecaed2b359559ac225c90a2b`; setup-node `49933ea5288caeca8642d1e84afbd3f7d6820020` | MIT | Not bundled in a product package | CI only | GitHub, Inc. and contributors | recorded | LICENSE files fetched at the pinned SHAs |
| GK-INS-001 | TDD, review, worktree, and verification practices | Inspiration | Multiple upstream projects | see acknowledgements | n/a | n/a | n/a | Gate-Keel implements its own orchestration | Referenced by name | Upstream authors retain their own works | recorded | `ACKNOWLEDGEMENTS.md` |
| GK-UNK-001 | Baseline zip restoration | Unknown | Unknown | restored from `D:\harness-kit.zip` according to earlier workspace records | historical workspace restore | n/a | unknown | Later rewritten in this working tree | Historical only | Unknown | blocked | Do not treat the zip as proof of authorship |

## Bundled versus fetched

Bundled in this repository today:

- original Gate-Keel files, ownership unverified
- adapted Contributor Covenant 2.1 text in `CODE_OF_CONDUCT.md`
- manifests that name upstream skills

Not bundled:

- upstream skill bodies
- skills CLI
- GitHub Action source

`package.json` exists for the local unpublished CLI. There is no `pyproject.toml` or vendored `node_modules`. Python scripts use the standard library plus local modules.

## CC BY-SA boundary

`differential-review` is not copied into this repository. The installer fetches it from the pinned upstream commit after explicit Restricted-skill acceptance.

`skills/deliver/fallbacks.md` contains a short Gate-Keel instruction for the missing-skill case. It does not reproduce the upstream skill.

Whether any future vendoring or rewriting of that skill would create Adapted Material under CC BY-SA 4.0 is a legal question. Until that happens, Gate-Keel keeps the skill separately distributed under CC BY-SA 4.0.

## Unknown and blocked items

- Original-file copyright ownership remains unverified.
- Employment or contractor IP status is unanswered.
- GitHub Action licenses were re-verified as MIT at the pinned SHAs. They remain CI-only.
- The historical zip restore is not treated as original-work evidence.
