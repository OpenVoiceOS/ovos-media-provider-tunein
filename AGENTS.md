# ovos-media-provider-tunein

An OVOS media provider plugin that gives TuneIn radio streams to the OCP pipeline.

## Map

| Path | Holds |
| :--- | :--- |
| `ovos_media_provider_tunein/__init__.py` | `TuneInMediaProvider`: search texts, score, TuneIn calls |
| `ovos_media_provider_tunein/locale/` | `tunein.voc` and `radio.voc` for each language |
| `ovos_media_provider_tunein/version.py` | Version, written by the release workflow |
| `pyproject.toml` | Dependencies and the `opm.media.provider` entry point `tunein` |
| `test/` | Provider tests with a stand-in for the TuneIn client, and dependency floor tests |
| `docs/` | User pages, and `check_examples.py`, which compares their tables with the source |

## Commands

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/python -m pytest test/        # build_tests.yml and coverage.yml
uvx ruff@0.15.22 check .                # lint.yml: ruff only reports, but actionlint findings fail the job
python3 docs/check_examples.py          # tables in README.md and docs/
```

The workflows call the shared workflows of `OpenVoiceOS/gh-automations`.
`license_tests.yml`, `pip_audit.yml`, `repo-health.yml` and `release-preview.yml` run more checks on pull requests.

## Rules that a test enforces

- The `ovos-plugin-manager` floor excludes 2.7.0a1, which has no `MediaProvider` template.
- `ovos-utils` is a declared dependency.
- `SERVED_MEDIA` is `{MediaType.RADIO}`.
- The first search text does not hold the name of TuneIn after a word such as "on".
- A request that names no station does no search.

## Rules for changes

- The release workflow writes `version.py` and `CHANGELOG.md`. Do not edit them.
- A change of a `.voc` file also changes the table in `docs/languages.md`.
- A change of a config key changes the table in `README.md`.
