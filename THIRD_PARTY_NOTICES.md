# Third-party notices

Date: 2026-12-26.

This file records third-party material that Gate-Keel bundles, installs, or invokes. It is not an Apache `NOTICE` file.

Gate-Keel is independently maintained. Listing a project here does not mean that project contributed to Gate-Keel or endorsed it.

Users obtain separately installed skill licenses from the upstream repositories at the pinned commits.

## Bundled adapted material

### Contributor Covenant 2.1

- Project: Contributor Covenant
- Original author / copyright: Contributor Covenant; later project statements identify Organization for Ethical Source. Confirm the preferred credit line if a public notice needs a copyright year.
- Source: https://www.contributor-covenant.org/version/2/1/code_of_conduct.html
- Repository tag: `2.1`
- Commit: `8a3be1350b07f38b53bbc7073f765a48c4c53ce1`
- File in Gate-Keel: `CODE_OF_CONDUCT.md`
- License at tag 2.1: Creative Commons Attribution 4.0 International
- License link: https://creativecommons.org/licenses/by/4.0/
- Included or installed separately: included, adapted
- Modified: yes. The enforcement contact is the repository maintainers; some Scope examples were omitted; the Enforcement Guidelines keep the four consequence titles and omit the original Community Impact and Consequence paragraphs; some original FAQ, translation, and Mozilla inspiration links were omitted from the body and restored in the attribution section where practical.
- Attribution obligations: credit the original, link the license, and indicate changes.
- Non-endorsement: Contributor Covenant and Organization for Ethical Source do not endorse Gate-Keel.

The current default branch of the Contributor Covenant repository later showed a different repository license. This project uses the 2.1 text and the license recorded at tag `2.1`.

## Separately installed skills

These skill bodies are not stored in this repository. The installer fetches them from the pinned commits. Gate-Keel does not relicense them.

### Matt Pocock skills

- Project: mattpocock/skills
- Original author / copyright holder: Matt Pocock
- Repository: https://github.com/mattpocock/skills
- Commit: `688f28b1fffc493a91d0d92f4a41ec1a8a853194`
- Selected skills: `grill-with-docs`, `grilling`, `domain-modeling`, `to-spec`, `to-tickets`, `tdd`, `diagnosing-bugs`, `code-review`, `codebase-design`
- License: MIT, Copyright (c) 2026 Matt Pocock
- License link: https://github.com/mattpocock/skills/blob/688f28b1fffc493a91d0d92f4a41ec1a8a853194/LICENSE
- Included or installed separately: installed separately
- Modified: no
- Attribution obligations: keep the MIT copyright and permission notice if copies are redistributed
- Non-endorsement: Matt Pocock does not endorse Gate-Keel

### Superpowers

- Project: Superpowers
- Original author / copyright holder: Jesse Vincent
- Repository: https://github.com/obra/superpowers
- Commit: `522986dabe61efd8bee711a6ffe30df679cf6195`
- Selected skills: `using-git-worktrees`, `verification-before-completion`
- License: MIT, Copyright (c) 2025 Jesse Vincent
- License link: https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/LICENSE
- Included or installed separately: installed separately
- Modified: no
- Attribution obligations: keep the MIT copyright and permission notice if copies are redistributed
- Non-endorsement: Jesse Vincent and Superpowers do not endorse Gate-Keel

### Ponytail

- Project: Ponytail
- Original author / copyright holder: DietrichGebert, as written in the upstream LICENSE
- Repository: https://github.com/DietrichGebert/ponytail
- Commit: `c01848810e995f356b91dfcf5d1d24fa8c5dda67`
- Selected skills: `ponytail`, `ponytail-review`
- License: MIT, Copyright (c) 2026 DietrichGebert
- License link: https://github.com/DietrichGebert/ponytail/blob/c01848810e995f356b91dfcf5d1d24fa8c5dda67/LICENSE
- Included or installed separately: installed separately
- Modified: no
- Attribution obligations: keep the MIT copyright and permission notice if copies are redistributed
- Non-endorsement: DietrichGebert does not endorse Gate-Keel

### I Have ADHD

- Project: I Have ADHD
- Original author / copyright holder: Ayoub Ghriss
- Repository: https://github.com/ayghri/i-have-adhd
- Commit: `658a9d0ff51e087300d864d8fa3569426337f997`
- Selected skills: `i-have-adhd`
- License: MIT, Copyright (c) 2026 Ayoub Ghriss
- License link: https://github.com/ayghri/i-have-adhd/blob/658a9d0ff51e087300d864d8fa3569426337f997/LICENSE
- Included or installed separately: installed separately
- Modified: no
- Attribution obligations: keep the MIT copyright and permission notice if copies are redistributed
- Non-endorsement: Ayoub Ghriss does not endorse Gate-Keel

### Trail of Bits differential-review

- Project: Trail of Bits skills
- Original author / copyright holder: Trail of Bits
- Repository: https://github.com/trailofbits/skills
- Commit: `c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5`
- Selected skills: `differential-review`
- License: CC BY-SA 4.0
- License link: https://creativecommons.org/licenses/by-sa/4.0/
- Upstream license file: https://github.com/trailofbits/skills/blob/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/LICENSE
- Included or installed separately: installed separately
- Modified: no
- Attribution obligations: if this skill or an adaptation is Shared, keep creator attribution, indicate modifications, and apply CC BY-SA 4.0 ShareAlike terms to Adapted Material
- Non-endorsement: Trail of Bits does not endorse Gate-Keel
- Special treatment: do not describe this skill as MIT or Apache-2.0. Do not bundle it into an Apache-2.0 package without a separate legal review.

No root `NOTICE` file was found at the five pinned skill commits.

## Installer and CI tools not bundled

### skills CLI

- Package: `skills@1.12.2`
- Repository: https://github.com/vercel-labs/skills
- License: MIT, Copyright (c) 2026 Vercel, Inc.
- Distribution: invoked by the installer through `npx`; not vendored

### GitHub Actions

The workflow references pinned SHAs of `actions/checkout`, `actions/setup-python`, and `actions/setup-node`. Those actions are CI tools, not Gate-Keel product files. LICENSE files at the pinned SHAs are MIT, Copyright (c) 2018 GitHub, Inc. and contributors.

## Future npm package

No npm package exists. If a later package redistributes this repository, it would currently contain original Gate-Keel files, manifests, and the adapted Code of Conduct. It would not contain upstream skill bodies unless someone vendors them. Vendoring would require the corresponding license texts and notices.
