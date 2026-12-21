# TL;DR — rqn-python-harness

## What it does

`rqn-python-harness` is a multi-agent Python standards harness (`pyproject.toml:1-7`, `README.md:1-3`). It distributes:

- a personal Ruff baseline (`configs/ruff/ruff.toml`), optional `ty` config (`configs/ty/ty.toml`), and three editable `ast-grep` rules (`configs/ast-grep/rules/`);
- a `PostToolUse` hook (`hooks/ruff_post_edit.py`) that runs `ruff check --fix` and `ruff format` after an agent writes or edits a Python file;
- a curated skill (`skills/python-personal-standards/SKILL.md` + 5 on-demand references) and Python-scoped rules (`rules/AGENTS.md`);
- project/script/editor templates (`templates/`);
- two CLI scripts: an idempotent installer (`scripts/install_harness.py`) and a read-only external-source auditor (`scripts/audit_sources.py`).

## Archetype

- **CLI tool** (`CONFIRMED`): `scripts/install_harness.py`, `scripts/audit_sources.py`, and `hooks/ruff_post_edit.py` are standalone stdlib-only Python entry points using `argparse` or stdin JSON (`pyproject.toml:7` has `dependencies = []`).
- **Agent plugin / configuration distribution package** (`CONFIRMED`): dual manifests (`plugin.json` for Antigravity, `.claude-plugin/plugin.json` for Claude Code), hook registries (`hooks.json`, `hooks/hooks.json`), configs, templates, and Markdown skills/rules.

Tracing strategy follows the CLI/hook execution strategy: trigger → argument/payload parsing → handler logic → filesystem/subprocess side effects.

## Major domains

| Domain | Path(s) |
| --- | --- |
| Plugin manifests & hook wiring | `plugin.json`, `hooks.json`, `.claude-plugin/plugin.json`, `hooks/hooks.json` |
| Auto-format hook | `hooks/ruff_post_edit.py` |
| Installer & uninstaller | `scripts/install_harness.py` |
| External source auditor | `scripts/audit_sources.py`, `docs/audit-inventory.md`, `docs/curation-matrix.md` |
| Static analysis configs | `configs/ruff/ruff.toml`, `configs/ty/ty.toml`, `configs/ast-grep/` |
| Agent rules & skill | `rules/AGENTS.md`, `skills/python-personal-standards/` |
| Templates | `templates/` |
| Automated verification | `tests/` |

## Main entry points

- `hooks/ruff_post_edit.py` (`main()`, triggered by agent `PostToolUse` hooks)
- `scripts/install_harness.py` (`main()`, CLI installer/uninstaller)
- `scripts/audit_sources.py` (`main()`, CLI read-only source auditor)

## Primary data stores & external services

- **No database, cache, or queue** (`CONFIRMED`). All state lives on the local filesystem:
  - User-level Ruff config: `%APPDATA%\ruff\ruff.toml` (or `--appdata`)
  - Antigravity plugin: `~/.gemini/config/plugins/rqn-python-harness`
  - Claude Code: `~/.claude/skills/python-personal-standards`, `~/.claude/hooks/rqn-python-harness/ruff_post_edit.py`, and `~/.claude/settings.json`
  - Optional skill copies: `~/.codex/skills/python-personal-standards`, `~/.agents/skills/python-personal-standards`
- **External CLI dependency**: `ruff` on `PATH` for the PostToolUse hook (`hooks/ruff_post_edit.py:114`). `uv`, `ty`, and `ast-grep-cli` are development/workflow tools documented in `README.md:30-56`.
- **External network services**: none at runtime (`CONFIRMED`).

## Biggest areas of complexity

1. Safe cross-target installation/uninstallation in `scripts/install_harness.py` (Windows directory junctions vs. copies, timestamped backups, idempotent `settings.json` hook merging without clobbering unrelated keys).
2. Dual-agent hook payload normalization and fail-open contract in `hooks/ruff_post_edit.py`.

## If you remember only 5 things

1. **Zero runtime dependencies**: all three Python entry points (`ruff_post_edit.py`, `install_harness.py`, `audit_sources.py`) use only the Python 3.12+ standard library.
2. **Fail-open hook contract**: `hooks/ruff_post_edit.py` always prints `{}` to stdout and exits `0`; diagnostics go strictly to stderr so an agent edit is never blocked.
3. **Dual plugin manifests**: root `plugin.json` + `hooks.json` serve Antigravity (`write_file|edit_file`); `.claude-plugin/plugin.json` + `hooks/hooks.json` serve Claude Code (`Write|Edit|MultiEdit|NotebookEdit`).
4. **Ruff config replacement rule**: `configs/ruff/ruff.toml` is installed as the user baseline, but any project-local `ruff.toml` or `[tool.ruff]` replaces it entirely rather than merging (`pyproject.toml:20-27`, `configs/ruff/ruff.toml:2`).
5. **Safe destructive operations**: `install_harness.py` backs up differing `ruff.toml`/`settings.json`, unlinks junctions without recursing into their targets, and never edits `~/.gemini/config/config.json` automatically (`plugins-json` mode only prints JSON).
