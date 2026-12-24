# AGENTS.md

## Purpose

Two OpenVoiceOS transformer plugins.
One translates a command into the primary language, and one translates the reply back.

## Map

| Path | Holds |
|---|---|
| `ovos_bidirectional_translation_plugin/__init__.py` | `UtteranceTranslator`, `DialogTranslator`, `MAX_LANG_DISTANCE` |
| `ovos_bidirectional_translation_plugin/version.py` | The version block that the release workflows write |
| `pyproject.toml` | Metadata, dependencies and the two entry points |
| `test/test_plugin.py` | Each entry point loads its class, and each transformer translates |
| `test/test_lang_matching.py` | Language tag matching and the native languages |
| `docs/` | User pages. `check_examples.py` compares their tables with the code |
| `.github/workflows/` | Callers of the `OpenVoiceOS/gh-automations` workflows, and `conventional-label.yml`, which runs its own job |

## Setup, tests and lint

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[dev]' pytest-cov ruff
.venv/bin/python -m pytest test/ --cov=ovos_bidirectional_translation_plugin
.venv/bin/ruff check . --exclude _gh_automations
python3 docs/check_examples.py
```

- `unit_tests.yml` runs `pytest` on `test/` with coverage.
- `build-tests.yml` builds the package and runs `pytest` on `test`.
- `lint.yml` runs `ruff check` with the `ruff` release that `gh-automations` pins.
  A different release can report other findings.
- No workflow runs `docs/check_examples.py`. Run it after a change of code or docs.

## Rules

- The entry point names are the keys that users write in `mycroft.conf`.
  `test/test_plugin.py` loads both by name.
- A language tag at a distance of `MAX_LANG_DISTANCE` (10) or less from a native language needs no translation,
  for example `pt-BR` with a native `pt-PT`.
  `test/test_lang_matching.py` checks examples of this.
- The release workflows write `version.py` and `CHANGELOG.md`. Do not edit them.
- Open pull requests against `dev`. A merge into `dev` publishes an alpha release,
  unless the pull request changes only documentation pages.
- Use a conventional commit title. `conventional-label.yml` labels the pull request from it.
- A change of an option, a default, a bus message or a context key needs the same change in `docs/`.
