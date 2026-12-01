# divide

[divide](https://github.com/divengine/divide) is a terminal IDE for developing code generators.

## Cases

The case identifiers come from divide's acceptance catalogue, [docs/acceptance-catalogue.md](https://github.com/divengine/divide/blob/main/docs/acceptance-catalogue.md), which also gives each case's use cases, preconditions, actions and expected results.

| Prefix | Layer |
|---|---|
| `AT-` | User journeys with Textual's Pilot |
| `RT-` | divide in a real terminal (tui-test) |

The acceptance tests run on Linux, in the `acceptance` and `terminal` jobs of divide's `tests` workflow. A set records one such run.

## Sets

| Set | Commit | Execution | Result |
|---|---|---|---|
| [2026-11-29-a602990-acceptance-linux](sets/2026-11-29-a602990-acceptance-linux/manifest.json) | [a602990](https://github.com/divengine/divide/commit/a6029903e165bcc8a97700375806447e844c3d92) | [tests run 46325404890](https://github.com/divengine/divide/actions/runs/46325404890), push to main | passed: AT-001, AT-010, RT-001, RT-002 |
| [2026-11-30-dd1d008-acceptance-linux](sets/2026-11-30-dd1d008-acceptance-linux/manifest.json) | [dd1d008](https://github.com/divengine/divide/commit/dd1d00891f1e98bab93c8aa1c8ac1f696000568c) | [tests run 46336434146](https://github.com/divengine/divide/actions/runs/46336434146), push to main | passed: AT-001, AT-010, RT-001, RT-002, with the screens at their checkpoints |
| [2026-11-30-1d59adf-release-acceptance-linux](sets/2026-11-30-1d59adf-release-acceptance-linux/manifest.json) | [1d59adf](https://github.com/divengine/divide/commit/1d59adf359eea5a8aab8542fba4eed00bb93542b), released as [v0.11.0](https://github.com/divengine/divide/releases/tag/v0.11.0) | [tests run 46428710980](https://github.com/divengine/divide/actions/runs/46428710980), push to main, attempt 1 | passed: AT-001, AT-010, AT-019 to AT-023, RT-001, RT-002, RT-005, with the screens at their checkpoints |

## Removals

None.
