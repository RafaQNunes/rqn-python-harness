# rqn-python-harness

Multi-agent Python harness (Antigravity, Claude Code, GitHub Copilot, Codex, generic agents).

## What is inside

| Path | Purpose |
|---|---|
| `skills/python-personal-standards/` | Core skill + 5 on-demand references |
| `hooks/ruff_post_edit.py`, `hooks.json`, `hooks/hooks.json` | Auto `ruff check --fix` + `ruff format` after agent edits (Antigravity / Claude Code) |
| `rules/AGENTS.md` | Python-scoped agent rules |
| `.github/instructions/python.instructions.md` | GitHub Copilot path-scoped instructions (`applyTo` Python files) |
| `configs/ruff/ruff.toml` | Personal baseline, installed to `%APPDATA%\ruff\ruff.toml` |
| `configs/ty/ty.toml` | Optional ty config |
| `configs/ast-grep/` | Editable rules: `no-float-for-currency`, `http-client-explicit-timeout`, `open-explicit-encoding` (+ tests) |
| `templates/` | pyproject, pre-commit/prek, PEP 723 script, logging, VS Code settings |
| `scripts/audit_sources.py` | Read-only audit of external sources -> `docs/audit-inventory.md` |
| `scripts/install_harness.py` | Installer (see below) |
| `docs/curation-matrix.md` | What was kept `[RUFF]/[AST-GREP]/[SKILL]` or `[DESCARTADO]` |

Upstream reference repositories (nothing is vendored):

- [wshobson/agents](https://github.com/wshobson/agents)
- [ludo-technologies/python-best-practices](https://github.com/ludo-technologies/python-best-practices)
- [astral-sh/ruff](https://github.com/astral-sh/ruff)
- [astral-sh/ruff-pre-commit](https://github.com/astral-sh/ruff-pre-commit)
- [trailofbits/skills](https://github.com/trailofbits/skills)

## Bootstrap tools

```powershell
irm https://astral.sh/uv/install.ps1 | iex
uv tool install ruff; uv tool install ty; uv tool install ast-grep-cli
```

## Install

```powershell
python scripts\install_harness.py --dry-run          # preview
python scripts\install_harness.py                    # ruff + antigravity + claude (copy mode)
python scripts\install_harness.py --mode junction --target antigravity
python scripts\install_harness.py --target codex agents copilot   # opt-in skill copies
python scripts\install_harness.py --uninstall
```

`--target all` = `ruff antigravity claude`. `--mode plugins-json` only prints the entry to register by hand
(`~/.gemini/config/config.json` is never edited). Existing differing `ruff.toml` / `settings.json` are backed up
(`*.bak-<timestamp>`). A project-local ruff config replaces (does not merge with) the user baseline.

## Develop

```powershell
uv sync                      # dev group: pytest, ruff, ty
uv run ruff check; uv run ruff format --check
uv run ty check
uv run pytest -v
ast-grep test --config configs/ast-grep/sgconfig.yml --skip-snapshot-tests
```
