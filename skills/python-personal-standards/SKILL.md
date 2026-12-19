---
name: python-personal-standards
description: Use when writing, reviewing or scaffolding Python code (scripts, CLIs, scrapers, data pipelines, FastAPI services, pytest suites, uv projects) to apply Rafael's personal conventions beyond what ruff already enforces.
---

# Python personal standards

Opinionated conventions that ruff/PEP 8 do NOT cover. Do not restate style rules; ruff handles them
(baseline: `%APPDATA%\ruff\ruff.toml`, auto-run by the harness hook). Load a reference only when needed.

## Decide the shape first

- One-off or single-file tool -> PEP 723 reference script (`uv run script.py`, inline `# /// script` block).
  Template Style: `templates/script_template.py.template`.
- Reusable, tested, multiple modules -> `src/` project managed by `uv` (`uv init --package`).
  Template pyproject.toml: `templates/pyproject.toml.template`.
- Tool stack: `uv` (envs/deps), `ruff` (lint+format), `ty` (types), `pytest`. See `references/modern-tooling-uv.md`.

## Always

- Money: `Decimal` (parse from `str`) or integer cents. Never `float`.
- Text I/O: explicit `encoding="utf-8"`; use `pathlib.Path`, never string paths (Windows-safe).
- Timeouts: every network call has an explicit timeout.
- Timezones: use aware datetimes (`datetime.now(UTC)`).
- Hashing for cache keys/dedup: `hashlib.md5(data, usedforsecurity=False)`.
- Type hints on public functions; modern syntax (`X | None`, `list[str]`).
- Secrets and sessions (`.env`, `.auth/`) stay out of tracked paths; list them in `.gitignore`.
- Naming: prefer descriptive full-word names over abbreviations (e.g., `user_repository.py`, `order_processing.py` over `usr_repo.py`, `ord_proc.py`).
- Imports: group imports in order — standard library, third-party, local — and use absolute imports exclusively (`from myproject.utils import ...`, not `from ..utils import ...`).
- Language: always write scripts in English (identifiers, docstrings, comments, logs, and CLI help/error messages).
- Docstrings: begin every module, class, and function with a multi-line English docstring with a blank line before the closing quotes, documenting purpose, args, returns, raises, `Attributes:` (for classes), and optional `Example:` doctests (auto-formatted by Ruff `docstring-code-format = true`):

  ```py
  def example(path: Path) -> int:
      """
      Complete description in English of what the function does.

      Args:
          path: Input file path.

      Returns:
          int: Number of processed items.

      Raises:
          ValueError: If the input path does not exist.

      # Add a blank line after the closing quotes.
      """

  ```

## CLIs

- Simple script: `argparse` with `formatter_class=argparse.ArgumentDefaultsHelpFormatter`.
- Multi-command tool: `typer` + `rich`.
- Entry point: `def main(argv: list[str] | None = None) -> int` and `raise SystemExit(main())`.

## Logging

1. If the project has `logging_setup.py` or `logging_utils.py`, import and use it.
2. Otherwise use stdlib `logging` via `templates/logging_setup.py.template`.
3. No `print()` for diagnostics in library code (ruff `T20` is on).

## Destructive operations (delete, move, overwrite, bulk rename)

- Provide `--dry-run` (default to safe where practical) and log what would happen.
- Resolve and verify the path is inside the intended root:
  `target = p.resolve(); target.relative_to(root.resolve())` before acting.
- Never follow junctions/symlinks blindly; on Windows check `Path.is_junction()` / `is_symlink()` and `os.unlink` them instead of recursive delete.

## Errors

- Catch specific exceptions; `except Exception` only at process boundaries, with logging.
- Fail fast on invalid input with a clear message; return non-zero exit codes from CLIs.

## Project documentation

- `CHANGELOG.md`: follow [Keep a Changelog](https://keepachangelog.com/) (`## [Unreleased]` with `Added`, `Changed`, `Fixed`).

## References (load on demand)

| Task | File |
|------|------|
| pandas / polars / duckdb / pyarrow / pyspark + delta | `references/data-eng-science.md` |
| HTTP scraping, browser automation, extraction | `references/extraction-scraping.md` |
| FastAPI, Pydantic, async backends | `references/apis-backend.md` |
| pytest design, fixtures, mocking | `references/testing-pytest.md` |
| uv, ruff, ty, ast-grep, pre-commit | `references/modern-tooling-uv.md` |

## Enforced by ast-grep (see `configs/ast-grep/`)

`no-float-for-currency`, `http-client-explicit-timeout`, `open-explicit-encoding`.
Run `ast-grep scan --config configs/ast-grep/sgconfig.yml <path>` to check them.
