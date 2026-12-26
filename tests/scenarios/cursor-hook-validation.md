# Cursor hook validation

Date: 2026-12-26.

Status words: Executed, Passed, Failed, Blocked, Not executed.

## Configuration

Committed project hooks now use:

```json
"command": "python ./hooks/guard.py"
```

`python3 ./hooks/guard.py` is no longer the committed command. On this Windows host, `python3` is still the Store stub and fails.

Installer-generated user hooks use the detected interpreter and an absolute `guard.py` path. Disposable example:

```text
"C:\Python313\python.exe" "D:\hk-m21\profile home\.cursor\hooks\guard.py"
```

Generated hooks set `failClosed: true` and `timeout: 10`.

User hooks run with cwd `~/.cursor/`. Project hooks run from the project root. Absolute script paths are required for user hooks.

## Script-level execution

These commands invoked `guard.py` directly. They are not proof that Cursor itself called the hook.

| Check | Status | Evidence |
| --- | --- | --- |
| `python ./hooks/guard.py` allow `npm test` | Executed, Passed | `{"permission": "allow"}` |
| Generated command from disposable `profile home\.cursor` allow | Executed, Passed | allow JSON, exit 0 |
| Deny `git push --force` | Executed, Passed | deny JSON, exit 0 |
| Ask `npm publish` | Executed, Passed | ask JSON, exit 0 |
| `beforeReadFile` deny `.env` | Executed, Passed | deny JSON |
| Missing interpreter | Executed, Passed | unit test `test_missing_interpreter_command_fails` |
| Timeout budget | Executed, Passed | guard returned in under 5 seconds |
| Working directory / branch check | Executed, Passed | unit test `test_cwd_is_used_for_branch_check` |
| `python3` on this Windows host | Executed, Failed as expected | Store stub |

Ask support is documented for `beforeShellExecution`. `beforeReadFile` is documented as allow/deny only. `preToolUse` ask is not enforced. `afterFileEdit` was not added.

File-edit tool restrictions remain unsupported.

## Actual Cursor hook invocation

| Check | Status | Notes |
| --- | --- | --- |
| Install into disposable Cursor profile | Partial | Files were written to `D:\hk-m21\profile home`. Cursor was not started against that profile. |
| Confirm Cursor loaded those hooks | Blocked | No isolated desktop session |
| Allowed operation proceeds in Cursor | Blocked | Guard JSON allow is not Cursor allow |
| Denied operation blocked in Cursor | Blocked | Guard JSON deny is not Cursor deny |
| Ask operation shows approval UI | Blocked | Guard JSON ask is not Cursor ask UI |
| Hook logs from Cursor | Not executed | Real account hook files were damaged during earlier validation; see `docs/INCIDENT_2026-12-26.md` |

Do not treat the presence of `hooks.json` as proof that the guard is active.

## Error handling

`guard.py` expects JSON on stdin. Empty stdin raises and exits non-zero. Generated hooks set `failClosed: true`, so a crash should block when Cursor actually runs the hook. That Cursor fail-closed path was not observed in the desktop app.
