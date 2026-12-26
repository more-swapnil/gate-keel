# Adapter compatibility

| Environment | Status | Notes |
| --- | --- | --- |
| Cursor / Grok Build | Current target | Skills, agents, and two hook events. Desktop slash commands have not been re-run in this cycle. |
| Claude Code | Not implemented | Native config and hook events differ. Do not copy `.cursor/` files. |
| Codex | Not implemented | Native config differs. Do not claim support. |
| Cloud Agents | Partial | User-level agents and hooks do not automatically reach Cloud Agents. Copy needed files into the repo. |

Windows unit tests and a sandbox installer cycle were executed locally. Linux and macOS desktop compatibility is not proven by those Windows results.

GitHub Actions are defined for Windows, Ubuntu, and macOS. They have not executed from this working tree yet. The GitHub repository is https://github.com/more-swapnil/gate-keel.
