# Recommended Reading Order

1. **`README.md`** — Understand what the harness packages, its upstream references, and how it is installed and tested.
2. **`pyproject.toml`** — Confirm runtime dependencies (none), dev toolchain (`pytest`, `ruff`, `ty`), and Ruff extension behavior.
3. **`plugin.json` and `.claude-plugin/plugin.json`** — See how the repo serves as a plugin for both Antigravity and Claude Code.
4. **`hooks.json` and `hooks/hooks.json`** — Compare the two agent hook matchers (`write_file|edit_file` vs `Write|Edit|MultiEdit|NotebookEdit`).
5. **`hooks/ruff_post_edit.py`** — Read the fail-open hook implementation and its 12-second subprocess timeout vs. 15-second hook timeout.
6. **`configs/ruff/ruff.toml` and `configs/ty/ty.toml`** — Learn the baseline linting, formatting, and type-checking settings.
7. **`configs/ast-grep/sgconfig.yml` and `configs/ast-grep/rules/*.yml`** — Inspect the 3 custom AST rules beyond Ruff.
8. **`rules/AGENTS.md` and `skills/python-personal-standards/SKILL.md`** — Read the curated conventions and see which topics live in on-demand `references/`.
9. **`scripts/install_harness.py`** — Trace target dispatch (`ruff`, `antigravity`, `claude`, `codex`, `agents`), safe junction unlinking, and `settings.json` merging.
10. **`scripts/audit_sources.py` and `docs/curation-matrix.md`** — Understand how upstream sources were audited and distilled.
11. **`tests/`** — Review the automated tests, especially `tests/test_skills_and_rules.py` which enforces the multi-line docstring contract on scripts, hooks, and templates.
