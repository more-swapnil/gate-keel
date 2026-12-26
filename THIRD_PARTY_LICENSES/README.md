# Third-party licenses

Date: 2026-12-26.

This directory holds license texts for third-party material that is actually bundled in this repository.

## Bundled

| Work | File in this repository | License text |
| --- | --- | --- |
| Contributor Covenant 2.1, adapted in `CODE_OF_CONDUCT.md` | `CODE_OF_CONDUCT.md` | `THIRD_PARTY_LICENSES/CC-BY-4.0.txt` |
| Developer Certificate of Origin 1.1 | `DCO` | The DCO file itself is the unmodified official text |

## Not bundled

Upstream skills are fetched from their original repositories at the commits in `integrations/skills/lock.yaml`. Their license files stay in those repositories. This project does not copy unused upstream license files into Gate-Keel.

Users obtain those licenses from:

- https://github.com/mattpocock/skills
- https://github.com/obra/superpowers
- https://github.com/DietrichGebert/ponytail
- https://github.com/ayghri/i-have-adhd
- https://github.com/trailofbits/skills

The installer invokes `npx skills@1.12.2`. That CLI is not vendored. Its license is MIT at tag `v1.12.2`.

GitHub Actions used by `.github/workflows/ci.yml` are CI tools, not product files.

## Future npm package

If an npm package redistributes this repository, include:

- `THIRD_PARTY_NOTICES.md`
- `THIRD_PARTY_LICENSES/` for every bundled third-party work
- any skill license texts, if skills are later vendored

Do not add a project `LICENSE` unless the maintainer later asks for one. Do not add upstream skill bodies to an npm package without the matching license texts and notices.
