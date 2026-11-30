# QA evidence

Public evidence of the quality checks of Divengine projects: what was tested, on which commit, how, and with what result.

Each **evidence set** is one execution of a project's checks (a CI run, or a documented local run), published as:
- a manifest;
- the files it lists.

Evidence sets are append-only: a set, once published, is never edited, and a correction is a new set that names the one it supersedes.

| Path | What it is |
|---|---|
| [POLICY.md](POLICY.md) | What may be published, what never is, and how a set is published |
| [docs/manifest.md](docs/manifest.md) | The evidence manifest, field by field |
| [docs/identifiers.md](docs/identifiers.md) | Case identifiers, set identifiers and execution references |
| `schema/manifest-v1.schema.json` | The manifest's JSON Schema (draft 2020-12) |
| `tools/validate.py` | The checks every publication must pass (Python 3 standard library only) |
| `projects/<project>/` | A project's evidence: its `README.md` and `sets/<set-id>/` |

## Layout

```
projects/
  divide/
    README.md                         the project, its catalogue, its case identifiers
    sets/
      2026-11-29-<commit7>-acceptance-linux/
        manifest.json                 the evidence manifest
        cases/AT-010/...              the files of each case
        logs/...                      the files of the whole set
```

## Checking a publication

```sh
python3 tools/validate.py            # every set
python3 tools/validate.py projects/divide/sets/<set-id>
python3 -m unittest discover -s tests
```

The same checks run on every pull request and push (`.github/workflows/validate.yml`).

## Projects

| Project | Repository | Evidence |
|---|---|---|
| divide | [divengine/divide](https://github.com/divengine/divide) | [projects/divide](projects/divide/README.md) |
| turbodoo | [divengine/turbodoo](https://github.com/divengine/turbodoo) | [projects/turbodoo](projects/turbodoo/README.md) |

## License

- Documentation and evidence: [CC BY 4.0](LICENSES/CC-BY-4.0.txt).
- Validation tools, schemas and tests: [MIT](LICENSES/MIT.txt).
- Third-party material keeps its own license.

See [LICENSE](LICENSE) for which files each covers, and [POLICY.md](POLICY.md) for third-party material.
