# turbodoo

[Turbodoo](https://github.com/divengine/turbodoo) is a terminal IDE for Odoo development.

## Cases

The case identifiers come from Turbodoo's acceptance catalogue, [docs/acceptance-catalogue.md](https://github.com/divengine/turbodoo/blob/main/docs/acceptance-catalogue.md), which also gives each case's preconditions, actions and expected results.

| Prefix | Layer |
|---|---|
| `AT-` | User journeys with Textual's Pilot |
| `RT-` | Turbodoo in a real terminal (tui-test) |

The acceptance tests run on Linux, in the `acceptance` and `terminal` jobs of Turbodoo's `tests` workflow. A set records one such run, cut from it by Turbodoo's `tools/qa_evidence.py`.

## Sets

| Set | Commit | Execution | Result |
|---|---|---|---|
| [2026-11-30-a7c65ca-acceptance-linux](sets/2026-11-30-a7c65ca-acceptance-linux/manifest.json) | [a7c65ca](https://github.com/divengine/turbodoo/commit/a7c65ca882a3fd627f12d880a5ef6a85d03e054e) | [tests run 46345232454](https://github.com/divengine/turbodoo/actions/runs/46345232454), push to main | passed: AT-001, AT-010, AT-011, AT-012, AT-013, AT-030, AT-031, AT-040, AT-050, RT-001, RT-002, with the screens at their checkpoints |

## Removals

None.
