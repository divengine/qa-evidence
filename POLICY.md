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
     - Two exceptions, for what the screens themselves carry. Loopback addresses (`127.0.0.1`, `localhost`) are the CI runner's own local servers. A terminal screenshot as SVG (Textual's export) may keep its own standard references, and only those: each exactly as the export writes it: the SVG namespace (`http://www.w3.org/2000/svg`), the four files of the public FiraCode 6.2.0 web font it names (`https://cdnjs.cloudflare.com/ajax/libs/firacode/6.2.0/` followed by `woff2/FiraCode-Regular.woff2`, `woff/FiraCode-Regular.woff`, `woff2/FiraCode-Bold.woff2` or `woff/FiraCode-Bold.woff`) and Textual's credit link (`https://www.textualize.io`). Any other address of those hosts (another version, file or path) is refused; a new one is added here and in the validator by a reviewed change. A screenshot is published as the execution produced it, so these are not removed.
4. **Human review.** A person reviews the set before it is merged, with the pull request's checklist. The validator does not replace that review: it catches only what it knows.
   - `main` takes changes only through pull requests that pass the `validate` check; force-pushes and deleting `main` are refused.
5. **Append-only.** Once merged, a set is never edited.
   - A mistake is corrected by a new set whose manifest names the old one in `supersedes`.
   - Content that must not be public is removed, and the removal is recorded in the project's `README.md`, with the date and the reason. A plain removal leaves the content in the repository's history, so the history is rewritten as well.

## Provenance

- A set records the execution it actually comes from: the repository, workflow, run, attempt and jobs of a CI run, or how a local run was made. It is never presented as another execution.
- The subject commit is the commit that execution tested. Evidence from a pull request's run names that run and that commit, never a later commit of `main`.
- For a project's first set, and for sets that stand for a release, the preferred execution is the first run of `main` after the change was merged.
- Screens and diagnostics (screenshots, terminal captures, process listings) are included where the execution produced them. A set does not make new ones after the fact and present them as part of that execution.

## Third-party material

- Original material here is published under CC BY 4.0 (documentation and evidence) or MIT (tools, schemas and tests): see [LICENSE](LICENSE).
- Third-party material keeps its own license. A set that includes any (output or screens of a third-party program beyond ordinary log lines, a third-party file) names it and its license in the file's `description` in the manifest, or in `notes`.
- Material whose license does not allow publishing it here is not published; the manifest refers to where it can be found instead.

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
