# Contributing

1. Read `AGENTS.md` and `docs/ARCHITECTURE.md`.
2. Stay inside the requested scope.
3. Do not vendor upstream skills.
4. Run the unit tests before proposing a change.

```bash
python -m unittest discover -s tests -v
```

Safety rules:

- Do not use `$home` or assign to `$HOME` in PowerShell.
- Do not run recursive deletion against an arbitrary directory.
- Test cleanup must use `python scripts/sandbox_manager.py cleanup --id <sandbox-id>`.
- Do not use the real user profile as a disposable test destination.

Contributors certify the Developer Certificate of Origin 1.1. See `DCO` and `CONTRIBUTING.md`.

Do not describe upstream integrations as official, endorsed, or certified.
