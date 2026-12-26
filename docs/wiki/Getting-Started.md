# Getting started

## After install

1. Restart Cursor / Grok Build.
2. Open the target repository.
3. Run `/new-project` once.
4. Review the detected commands and `engineering/test-reports/baseline.md`.
5. For each change, run `/deliver <what you want>`.

`/new-project` inspects the repository and writes `engineering/` context. It does not change application code.

If `engineering/` already exists, open the repo and run `/deliver`. If T1 or T2 work needs `engineering/` and it is missing, run `/new-project` first.

## First change

Use a small T0 request if you are validating the workflow. T0 still requires human G3 before merge.

Desktop slash-command runs have not been re-verified in this release cycle. Treat in-app behaviour as unverified until a human runs it.
