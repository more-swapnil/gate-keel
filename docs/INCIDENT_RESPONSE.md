# Incident response

This document is for operators. Coding agents must not recover personal data, inspect a damaged real user profile, or run recursive deletion against a real account unless a human has taken over and is following a recovery plan outside this kit.

Development-environment recovery and application-level rollback are different activities.

| Activity | What it covers | Who decides |
| --- | --- | --- |
| Development-environment recovery | A developer machine, user profile, local repos, local tool config, secrets on disk | The human operator |
| Application-level rollback | A deployed service, database migration, feature flag, or release artifact | The human operator, using the project's release process |

The Gate-Keel installer `--rollback` restores files that this kit wrote during an install session. It does not restore a deleted user profile. It does not roll back an application.

## Accidental file deletion

1. Stop further writes to the affected volume if recovery of the deleted files is still possible.
2. Do not run cleanup, uninstall, `git clean`, or recursive delete against the affected path.
3. Record the command, working directory, resolved path if known, and time.
4. Identify whether the target was a registered Gate-Keel sandbox or a real user path. If it cannot be proven to be a registered sandbox, treat it as a real path.
5. Recovery of personal or project files is a human activity: backups, volume shadow copies, cloud version history, or professional recovery. Do not assign that recovery to a coding agent.
6. After the human recovery decision, repair kit state only in disposable sandboxes or in the repository working tree, as the human directs.

## Destructive command execution

Examples: `Remove-Item -Recurse -Force`, `rm -rf`, `rd /s`, `rmdir /s`, or a script that deletes a tree.

1. Stop the command if it is still running. Stopping it does not undo deletion that already happened.
2. Do not re-run the command to "see what it does".
3. Resolve and record the complete path the command actually used. Do not assume a variable such as `$home` pointed at a test directory. In PowerShell, `$HOME` and `$home` are the real profile.
4. If the target was not a registered sandbox created by `scripts/sandbox_manager.py`, treat the event as possible real-data loss.
5. Preserve logs, terminal output, and the command text. Do not print secrets that appear in those logs.
6. Follow the accidental-deletion steps above.

## Data loss

1. Separate confirmed loss from unknown loss. Do not claim that all affected files are known.
2. Do not use the coding agent to scan the real user profile for missing personal files.
3. Prefer restoring from a known backup chosen by the human.
4. After the human decides recovery is complete or abandoned, reinstall tools from documented installers. Do not copy unknown leftovers over a restored profile without a human review.
5. Re-run kit tests only inside a validated sandbox root.

## Secret exposure

1. Assume a secret that was printed, committed, or copied to an untrusted location is compromised.
2. Do not paste secret values into chat, tickets, or reports.
3. The human rotates the exposed credential at the issuing system.
4. Remove the secret from the working tree if it is still present, without printing it.
5. If the secret was committed, follow the project's secret-incident process. Rewriting published history is a human decision.
6. Agent hooks that block reading `.env` and key files are guardrails, not a complete secret-management system.

## Invalid installation

An invalid installation means Gate-Keel files were written to the wrong home, merged incorrectly, or left in a partial state.

1. Do not "fix" an invalid install by recursively deleting the target home.
2. Use `python scripts/harness_install.py --home <path> --dry-run` only when `<path>` is a location the human has approved.
3. `--rollback` restores files from the install journal for that home. It is application-or-kit rollback, not profile recovery.
4. `--uninstall` removes unchanged managed files recorded in the manifest. It does not authorize deletion of the home directory, the real user profile, or unrelated files.
5. `--yes`, `--approve-conflicts`, and any `--force` flag do not authorize recursive cleanup of an arbitrary directory.
6. If the install target was the real user profile during an incident, stop and wait for the human. Do not uninstall or roll back that account from an agent session unless the human explicitly starts that work after recovery planning.

## Failed rollback

1. Stop. Do not retry rollback in a loop.
2. Read the rollback or uninstall report if the kit wrote one under the approved `--home`. Do not search the real profile for missing personal files.
3. Compare remaining kit files with the manifest. Preserve modified managed files.
4. If rollback failed because the target is a real account affected by an incident, return to human recovery. Kit rollback cannot reconstruct deleted personal data.
5. If rollback failed inside a registered sandbox, clean that sandbox only through `python scripts/sandbox_manager.py cleanup --id <sandbox-id>` after the manager validates ownership.
6. Record the failure. Do not claim success without the command output.

## What agents must do

- Deny recursive deletion of any directory that is not a registered sandbox cleanup performed by the sandbox manager.
- If the target cannot be proven safe, DENY.
- Do not use `$home` or assign to `$HOME` in PowerShell.
- Do not inspect or restore the affected real user profile during Milestone 2.2 or similar kit work.
