# Product identity

Date: 2026-12-26.

The central name source is `product_identity.yaml`.

Public GitHub repository: https://github.com/more-swapnil/gate-keel

The npm package is unpublished until a human publishes it. A 404 on the npm registry is not a reservation.

## Human decision

On 2026-12-26 the human approved **gate-keel**.

Public display name: **Gate-Keel**.

Repository name, npm package name, and CLI name: `gate-keel`.

Harness Kit remains retired as the public identity.

## Current identity

| Field | Value |
| --- | --- |
| Public name | Gate-Keel |
| Repository name | `gate-keel` |
| GitHub repository | `https://github.com/more-swapnil/gate-keel` |
| npm package name | `gate-keel` |
| CLI name | `gate-keel` |
| Local working name | Gate-Keel |
| Local repository name | `gate-keel` |
| Version | `1.0.0` |
| Copyright holder | Swapnil More |
| License type | none |
| License status | not-required |
| Compatibility state directory | `.harness-kit/` |
| Public identity status | approved |

## Recheck

2026-12-26:

| Check | Result |
| --- | --- |
| GitHub `more-swapnil/gate-keel` | Public SHA-1 repository. Before this release push, `main` had a placeholder README and a GitHub template `SECURITY.md`. |
| npm `gate-keel` | 404 |

These npm 404 results are not reservations. Recheck again before npm publication.

## Why Harness Kit was retired publicly

`harnessprotocol/harness-kit` is close to this project. It already offers AI coding environment configuration, skills, MCP servers, hooks, instructions, permissions, cross-environment support, an npm CLI, and configuration synchronization.

| Name | Evidence | Confusion risk |
| --- | --- | --- |
| `harnessprotocol/harness-kit` | GitHub project; npm `@harnessprotocol/cli`; CLI commands `harness-kit` and `harness` | High |
| `@harness-kit/cli` | npm package from `timezlab/harness-kit`; CLI command `harness-kit` | High |
| `harnesskit` | npm package `harnesskit@0.1.1` | High |
| `harness-kit` unscoped npm | Registry returned 404 on 2026-12-26 | Unused on that check. A 404 is not a reservation. |

## Compatibility

- Keep installer state under `.harness-kit/`.
- Keep `HARNESS_KIT_TEST_ROOT` and existing sandbox marker names.
- Keep script filenames such as `scripts/harness_install.py`.
- Do not run `npx harness-kit`.
- After publication, the public command is `npx gate-keel`.
- Claude Code and Codex adapters are not implemented.
