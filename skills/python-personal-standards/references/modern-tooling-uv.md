# Modern tooling: uv, ruff, ty, ast-grep

## uv
- New project: `uv init --package name`; deps: `uv add x`, dev: `uv add --dev pytest` (PEP 735 `[dependency-groups]`).
- Run: `uv run pytest`, `uv run script.py`; single-file scripts: `uv add --script script.py httpx` (PEP 723).
- CLI tools globally: `uv tool install ruff ty ast-grep-cli`; one-off: `uvx <tool>`.
- Commit `uv.lock`; pin `requires-python`. Python versions: `uv python install 3.12`.

## ruff
- Baseline user config: `%APPDATA%\ruff\ruff.toml` (installed by this harness). A project config
  (`ruff.toml` / `[tool.ruff]`) completely replaces it; use `extend = "..."` to inherit.
- Commands: `ruff check --fix`, `ruff format`; CI: `ruff check` + `ruff format --check`.
- Inline suppression only with a code and reason: `# noqa: S101  reason`.

## ty (type checker / language server)
- `ty check` (project) or `uvx ty check path`; config in `ty.toml` or `[tool.ty]`.
- Editor: VS Code extension `astral-sh.ty`; pair with `charliermarsh.ruff`.

## ast-grep
- Project-specific lint rules as YAML in `configs/ast-grep/rules/`; test with `ast-grep test`.
- Scan: `ast-grep scan --config configs/ast-grep/sgconfig.yml src/`.
- Use for semantic checks ruff cannot express (e.g. `httpx.get` without `timeout`).

## pre-commit / prek
- Template: `templates/.pre-commit-config.yaml` (`ruff-check --fix` before `ruff-format`) or `templates/prek.toml`.
- Pin hook revisions; run `pre-commit run -a` / `prek run -a` after changes.
