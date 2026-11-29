# The evidence manifest (version 1)

Each set has a `manifest.json` at its root: UTF-8 JSON, checked by `schema/manifest-v1.schema.json` and `tools/validate.py`.

```json
{
  "manifest_version": 1,
  "set": "2026-11-29-4eee2b7-acceptance-linux",
  "project": "divide",
  "suite": "acceptance-linux",
  "subject": {
    "repository": "divengine/divide",
    "commit": "4eee2b73c158ad4a78b67812dd7dc13de1cb6890",
    "ref": "main"
  },
  "catalogue": {
    "repository": "divengine/divide",
    "path": "docs/acceptance-catalogue.md",
    "commit": "4eee2b73c158ad4a78b67812dd7dc13de1cb6890"
  },
  "execution": {
    "kind": "github-actions",
    "repository": "divengine/divide",
    "workflow": "tests",
    "run_id": 46300000000,
    "run_attempt": 1,
    "url": "https://github.com/divengine/divide/actions/runs/46300000000",
    "jobs": [
      {"name": "Acceptance journeys (Linux)", "result": "success",
       "url": "https://github.com/divengine/divide/actions/runs/46300000000/job/141400000000"}
    ]
  },
  "environment": {"os": "ubuntu-latest", "python": "3.12", "tools": {"tui-test": "0.1.1"}},
  "started_at": "2026-11-29T20:30:00Z",
  "finished_at": "2026-11-29T20:31:00Z",
  "result": "passed",
  "cases": [
    {"id": "AT-010", "title": "Run examples/generator from divide", "result": "passed",
     "duration_seconds": 4.9, "files": ["logs/acceptance.txt"]}
  ],
  "files": [
    {"path": "logs/acceptance.txt", "sha256": "<64 hex>", "bytes": 1234, "media_type": "text/plain",
     "description": "pytest -v output of the job, cut from the run's log"}
  ],
  "supersedes": null,
  "notes": ""
}
```

## Fields

| Field | Required | Meaning |
|---|---|---|
| `manifest_version` | yes | `1` |
| `set` | yes | The set identifier; the same as the set's folder name (see [identifiers.md](identifiers.md)) |
| `project` | yes | The folder under `projects/` |
| `suite` | yes | What ran; the last part of `set` |
| `subject` | yes | The tested code: `repository` (`owner/name`, public), `commit` (40 hexadecimal characters), optional `ref` |
| `catalogue` | yes | Where the case identifiers are defined: `repository`, `path`, `commit` |
| `execution` | yes | Where the evidence comes from (see [identifiers.md](identifiers.md#execution-references)) |
| `environment` | no | Operating system, language versions and tool versions, as free text values |
| `started_at`, `finished_at` | yes | UTC, ISO 8601 with `Z` |
| `result` | yes | The set's outcome: `passed` (every case passed), `failed` (any failed), `partial` (some did not run) |
| `cases` | yes | One entry per case. Each has: `id`; `title`; `result` (`passed`, `failed`, `skipped`, `error`); optional `duration_seconds`; and `files`, the paths of its evidence, each also listed in `files` below |
| `files` | yes | Every file of the set except the manifest. Each has: `path` (relative to the set, `/` separators, no `..`); `sha256`; `bytes`; `media_type`; optional `description`. A file on disk that is not listed fails the check, and so does a listed file that is missing |
| `supersedes` | no | The set this one corrects, or `null` |
| `notes` | no | Plain text: anything a reader needs to read the set correctly |

The order of `cases` follows the catalogue. The order of `files` is free.
