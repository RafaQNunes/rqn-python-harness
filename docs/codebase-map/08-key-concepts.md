# Key Concepts

## Dual-Agent Plugin Model

The repository simultaneously acts as:
- An **Antigravity plugin** via root `plugin.json` and `hooks.json` (`write_file|edit_file`).
- A **Claude Code plugin** via `.claude-plugin/plugin.json` and `hooks/hooks.json` (`Write|Edit|MultiEdit|NotebookEdit`).
- A **standalone skill source** for opt-in agents (`codex`, `agents`).

## Fail-Open PostToolUse Hook

`hooks/ruff_post_edit.py` must never block an agent edit. It catches all exceptions, forwards Ruff output only to `stderr`, always writes `{}` to `stdout`, and always exits `0`.

## Ruff Baseline Replacement vs. Merging

`configs/ruff/ruff.toml` is installed to `%APPDATA%\ruff\ruff.toml`. In Ruff, any project-local `ruff.toml` or `[tool.ruff]` replaces the user baseline completely. Even inside this repo, `pyproject.toml:20-27` uses `extend = "configs/ruff/ruff.toml"` and restates `per-file-ignores` because Ruff resolves extended-config globs relative to the extended file's directory.

## Three-Tier Convention Enforcement

1. **`[RUFF]`** (`configs/ruff/ruff.toml`) — automated lint + format.
2. **`[AST-GREP]`** (`configs/ast-grep/rules/*.yml`) — structural checks Ruff does not cover (`no-float-for-currency`, `http-client-explicit-timeout`, `open-explicit-encoding`).
3. **`[SKILL]`** (`skills/python-personal-standards/SKILL.md` + `references/`) — design, workflow, and domain conventions.

## Follow one real request

```text
Agent calls write_file("src/app.py")
→ hooks.json matches "write_file|edit_file"
→ python hooks/ruff_post_edit.py (stdin JSON payload)
→ extract_path() reads toolCall.args.Path
→ resolve_target() validates suffix (.py) and path.is_file()
→ run_ruff() runs `ruff check --fix` then `ruff format` (timeout 12s each)
→ stderr receives any diagnostics; stdout receives "{}"
→ exit code 0
```
