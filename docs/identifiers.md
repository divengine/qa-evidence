# Identifiers and references

## Case identifiers

A **case** is one scenario or check of a project's catalogue.

- **Inside a project**, a case keeps the identifier its catalogue gives it, for example divide's `AT-010` or `RT-002`.
  - The pattern is `^[A-Z]{2,4}-[0-9]{3}$`: a prefix of 2 to 4 capital letters for the kind of case, a hyphen and three digits.
  - It is stable: never reused, never renumbered.
- **Across projects**, a case is named `<project>:<case-id>`, for example `divide:AT-010`.
- **The catalogue.** The manifest names the catalogue the identifiers come from: its repository, path and commit. A reader can then find the case's preconditions, actions and expected results as they were when it ran.

## Set identifiers

An evidence set is named `<date>-<commit7>-<suite>`:
- `<date>`: the UTC date the execution started (`YYYY-MM-DD`);
- `<commit7>`: the first seven characters of the tested commit;
- `<suite>`: lower case letters, digits and hyphens, naming what ran, for example `acceptance-linux`.

Example: `2026-11-29-4eee2b7-acceptance-linux`.

The set's folder has that name, and the manifest's `set` field repeats it. A second set for the same date, commit and suite adds `-2`, `-3`... to the suite.

## Execution references

The manifest's `execution` says where the evidence comes from:

| `kind` | Required fields | Meaning |
|---|---|---|
| `github-actions` | `repository`, `run_id`, `run_attempt`, `url`, `workflow`, `jobs` | A public GitHub Actions run. `url` is the run's page; each job has its name, its result and its page. |
| `local` | `description` | A run on a developer's machine, described in a sentence, with no machine or person named. It is accepted only when CI cannot run the check, and the manifest's `notes` say why. |

The tested code is always a public commit: `subject.repository` and `subject.commit` (40 hexadecimal characters).
