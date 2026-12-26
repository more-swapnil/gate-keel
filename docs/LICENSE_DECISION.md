# License decision

Date: 2026-12-26.

This document is the source of truth for project licensing. It is not legal advice.

## Current human decision

On 2026-12-26 the maintainer stated that a project copyright `LICENSE` is not required.

Current status:

- no project `LICENSE` file
- no Apache-2.0 grant is in force
- third-party credit and upstream licenses remain required
- this is not a claim that the repository is public domain

## Copyright holder

Recorded copyright holder for original project code: **Swapnil More**.

This records the name supplied by the human. It does not invent copyright claims for third-party contributors.

## Third-party skill licensing

Verified at the pinned commits:

| Source | Commit | License file |
| --- | --- | --- |
| mattpocock/skills | `688f28b1fffc493a91d0d92f4a41ec1a8a853194` | MIT, Copyright (c) 2026 Matt Pocock |
| obra/superpowers | `522986dabe61efd8bee711a6ffe30df679cf6195` | MIT, Copyright (c) 2025 Jesse Vincent |
| DietrichGebert/ponytail | `c01848810e995f356b91dfcf5d1d24fa8c5dda67` | MIT, Copyright (c) 2026 DietrichGebert |
| ayghri/i-have-adhd | `658a9d0ff51e087300d864d8fa3569426337f997` | MIT, Copyright (c) 2026 Ayoub Ghriss |
| trailofbits/skills | `c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5` | CC BY-SA 4.0 |

This repository does not vendor those skills. The installer fetches them from upstream. Redistributing copies still requires the upstream license terms.

## Attribution requirements

- Keep `docs/SKILL_INTEGRATION.md` and `integrations/skills/sources.yaml` license table.
- Keep MIT copyright notices for Matt Pocock, Jesse Vincent, DietrichGebert, and Ayoub Ghriss.
- Keep Trail of Bits attribution. Do not describe `differential-review` as MIT or Apache-2.0.
- If a future package vendors any skill, include that skill's license text and notices.
- Contributor Covenant 2.1 attribution stays in `CODE_OF_CONDUCT.md`. The adapted text remains CC BY 4.0. See `THIRD_PARTY_NOTICES.md` and `THIRD_PARTY_LICENSES/CC-BY-4.0.txt`.

## Decision status

- Project copyright `LICENSE`: **not required, per the maintainer on 2026-12-26**.
- Copyright holder name: **Swapnil More, recorded**.
- Final `LICENSE` file: **not added**.
- Upstream skills: **not relicensed**. Credit remains in `THIRD_PARTY_NOTICES.md`.
