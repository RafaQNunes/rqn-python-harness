# RQN Python Harness — Scoped Rules

Apply only when working on Python (`.py`, `.pyi`, `.ipynb`, `pyproject.toml`). Ignore otherwise.

## Automatic tooling

- Python files are auto-fixed and formatted by `ruff` after every write/edit (PostToolUse hook).
  Do not hand-format, and re-read a file before a follow-up edit if it may have been reformatted.
- Baseline config lives at `%APPDATA%\ruff\ruff.toml`; a project-local `ruff.toml` or
  `[tool.ruff]` replaces it entirely (no merging).
- Type checking uses `ty` (`ty check`); tooling and envs use `uv`.

## Conventions (details in skill `python-personal-standards`)

- Money: `Decimal` or integer cents, never `float`.
- Always `encoding="utf-8"` on text I/O; prefer `pathlib`.
- HTTP calls (`httpx`/`requests`) always set an explicit timeout.
- Destructive scripts: provide `--dry-run` and guard paths with `.resolve()`.
- Logging: use project-local `logging_setup.py` / `logging_utils.py` if present.
- Single-file scripts use PEP 723 inline metadata; larger work uses a `src/` project.
- Language: write all scripts (identifiers, docstrings, comments, logs, CLI text) in English.
- Docstrings: start every module, class, and function with a multi-line English docstring (`"""\nDescription...\n\nArgs: ...\n\n"""`).
- Naming & imports: use descriptive full-word names; group imports (stdlib, third-party, local) and use absolute imports exclusively.
- Project docs: Keep a Changelog for `CHANGELOG.md`.
- Do not restate PEP 8 / ruff-covered style in reviews; focus on behavior and design.

## Verification

- Run `ruff check`, `ruff format --check`, `ty check` and `pytest` before claiming done.
