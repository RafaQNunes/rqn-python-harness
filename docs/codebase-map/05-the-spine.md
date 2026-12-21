# The Spine

If you only have one hour to understand `rqn-python-harness`, read these files in order:

| # | Path | Responsibility | Why it matters |
| --- | --- | --- | --- |
| 1 | `README.md` | Overview, layout table, install & dev commands | Fastest orientation to targets, modes, and verification commands. |
| 2 | `pyproject.toml` | Project metadata, dev dependency group (`pytest`, `ruff`, `ty`), Ruff config extension | Shows Python 3.12+ requirement, zero runtime deps, and the extended-config glob caveat. |
| 3 | `hooks/ruff_post_edit.py` | PostToolUse auto-fix and auto-format hook | Core runtime automation; defines the dual-agent payload parser and fail-open contract. |
| 4 | `hooks.json` & `hooks/hooks.json` | Antigravity and Claude Code hook registrations | Shows how agent tool names map to the same Python script with a 15s timeout. |
| 5 | `scripts/install_harness.py` | Cross-target installer and uninstaller | Holds all deployment logic: backups, Windows junctions, idempotent `settings.json` merging, and safety guards. |
| 6 | `configs/ruff/ruff.toml` | Personal Ruff baseline config | Defines active lint rules, `B008` FastAPI/Typer allow-list, unanchored `per-file-ignores`, and formatter settings. |
| 7 | `skills/python-personal-standards/SKILL.md` | Core agent conventions skill | Defines non-Ruff standards (money, encoding, timeouts, docstrings, naming, imports, destructive ops). |
| 8 | `rules/AGENTS.md` | Python-scoped agent instructions | Concise always-on rules paired with the skill and PostToolUse hook. |
| 9 | `scripts/audit_sources.py` | Read-only external source scanner | Documents how upstream repositories were inventoried and flagged (hooks, truncated skills). |
| 10 | `docs/curation-matrix.md` | Decision log for `[RUFF]`, `[AST-GREP]`, `[SKILL]`, `[DESCARTADO]` | Explains *why* each convention or upstream item was kept or dropped. |
