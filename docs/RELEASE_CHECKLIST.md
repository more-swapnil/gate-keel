# Release checklist

Date: 2026-12-26.
Version: `1.0.0`.

This checklist records the `1.0.0` GitHub release preparation. npm publication remains a separate human step.

## Prepared in this tree

- [x] Version set to `1.0.0` in `VERSION`, `package.json`, and `product_identity.yaml`
- [x] Unnecessary milestone, assessment, and audit drafts removed
- [x] Current product, security, incident, and attribution docs retained
- [x] Public README written
- [x] Wiki guides written in `docs/wiki/`
- [x] Project copyright `LICENSE` recorded as not required; no `LICENSE` file
- [x] Third-party credit retained in `THIRD_PARTY_NOTICES.md` and `ACKNOWLEDGEMENTS.md`
- [x] Local CLI wraps the proven installer
- [x] Default install still contains only Approved skills
- [x] npm name `gate-keel` rechecked on 2026-12-26: registry returned 404. A 404 is not a reservation.
- [x] GitHub repository recorded: https://github.com/more-swapnil/gate-keel

## Release steps

- [ ] Review `THIRD_PARTY_NOTICES.md` and `ACKNOWLEDGEMENTS.md`
- [ ] Commit the release tree
- [ ] Create tag `v1.0.0`
- [ ] Push to `https://github.com/more-swapnil/gate-keel.git` and run GitHub Actions on Windows, Ubuntu, and macOS
- [ ] Publish the GitHub wiki from `docs/wiki/`
- [ ] Create the GitHub release for `v1.0.0`
- [ ] Run desktop `/new-project` and `/deliver` on a throwaway repo
- [ ] Confirm Cursor invokes `hooks/guard.py`
- [ ] Recheck `gate-keel` on the Git host, npm, and public web
- [ ] Publish with `npm publish` only after the human review
- [ ] After publication, confirm `npx gate-keel --version` prints `1.0.0`

## Still unverified in this environment

- Desktop slash commands
- Live Cursor hook invocation
- GitHub Actions
- Linux and macOS local runs
- Public `npx gate-keel`, because the package is unpublished

## Verification commands

```bash
python -m py_compile hooks/guard.py scripts/harness_install.py scripts/fs_safety.py scripts/sandbox_manager.py scripts/worktree_policy.py scripts/gate_policy.py scripts/kit_version.py scripts/compliance_check.py
python scripts/kit_version.py
python scripts/compliance_check.py
python -m unittest discover -s tests -v
node bin/gate-keel.js --version
bash -n install.sh
```

Do not run `npm publish` from this checklist alone.
