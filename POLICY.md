# Publication policy

This repository is public. Everything in it can be read, copied and kept by anyone, forever.

## What may be published

- **Results** of a project's own checks: which cases ran, on which commit, with what outcome and duration.
- **Logs and reports** of those checks: test runner output, CI job logs, reports a project's tools write.
- **Screens** of the project's own software: screenshots, terminal captures, recordings. They are made from **synthetic data**: example projects, fixtures and test inputs that are already public.
- **References** to public executions: the public CI run, job and commit the evidence comes from.

## What is never published

- **Secrets:** tokens, keys, passwords, cookies, signed URLs, connection strings, and any file that holds one.
- **Personal data:** e-mail addresses, names other than a public account's handle, addresses, phone numbers, and anything that identifies a person who did not publish it.
- **Private systems and corporate information:** names, addresses, identifiers or content of private servers, internal tools, project management records, tickets, customers, contracts or companies.
  - Evidence refers only to public repositories, public commits and public CI runs.
- **Non-synthetic data:** data that is not synthetic, even when a check used it.
- **Local paths that identify a machine or a person:** a user's home folder, for example. CI runners' generic paths (`/home/runner/...`, `D:\a\...`) are fine.

When in doubt, it is not published.

## How a set is published

1. **Pull request.** A set is added by a pull request that adds exactly one folder, `projects/<project>/sets/<set-id>/`, and changes nothing outside it, except the project's `README.md` index.
2. **Manifest.** The manifest lists every file of the set with its SHA-256 and size. A file that is not listed is not published.
3. **Validation.** `tools/validate.py` must pass. It checks:
   - the layout and the manifest (the schema's rules);
   - the hashes and sizes;
   - the limits;
   - content that must never be published: e-mail addresses, known secret formats, private key blocks, home folders, links to hosts other than GitHub's.
4. **Human review.** A person reviews the set before it is merged. The validator does not replace that review: it catches only what it knows.
5. **Append-only.** Once merged, a set is never edited.
   - A mistake is corrected by a new set whose manifest names the old one in `supersedes`.
   - Content that must not be public is removed, and the removal is recorded in the project's `README.md`, with the date and the reason. A plain removal leaves the content in the repository's history, so the history is rewritten as well.

## Limits

| | Limit |
|---|---|
| One file | 5 MB |
| One set | 25 MB |
| Text files | UTF-8 |
| Text style | English; no em dashes (use a hyphen or other punctuation) |

Larger material (long recordings, big logs) stays in the CI run's own artifacts, and the manifest refers to them by URL.

## Independence

This repository depends on nothing private. Its checks run with Python's standard library on GitHub's own runners, and every link points to a public page.
