# Contributor rights

Date: 2026-12-26.

This document records the contribution process. It does not collect contributor consent in advance, and it does not invent a Contributor License Agreement.

## Developer Certificate of Origin

Gate-Keel adopts the Developer Certificate of Origin, version 1.1. The unmodified text is in `DCO`.

Official reference: https://developercertificate.org/

A DCO sign-off certifies that the contributor has the right to submit the work under the license indicated for that file. It is not an assignment of copyright to Swapnil More. It does not transfer ownership.

## Sign-off

When Git publishing is later authorized, contributions should include:

```text
Signed-off-by: Contributor Name <contributor@example.com>
```

Use:

```bash
git commit -s
```

Do not represent the repository as granting Apache-2.0. The maintainer stated that a project copyright `LICENSE` is not required.

## What a contributor must certify

A contributor must certify that:

- they created the work or have the legal right to submit it
- any previous third-party work is appropriately licensed
- third-party notices are preserved
- they are not submitting confidential or employer-owned material without authorization
- they agree to the project's stated contribution terms in `CONTRIBUTING.md`

## Provenance review

Maintainers review provenance for:

- copied code
- copied documentation
- skill contributions
- templates
- external scripts
- generated files
- AI-assisted submissions that contain external source material

AI assistance alone is not a reason to reject an independently written contribution. The review looks at origin, rights, and notices.

## CLA

No Contributor License Agreement is adopted. If the maintainer later wants copyright assignment or extra contributor grants, obtain a professionally drafted CLA before using one. Do not copy the Apache Software Foundation CLA and treat it as Gate-Keel's agreement.

## Third-party skills

Do not submit upstream skill text as original Gate-Keel code. Do not relicense Trail of Bits `differential-review` as MIT or Apache-2.0.
