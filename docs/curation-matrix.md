# Curation matrix

Sources (upstream, read-only; see `audit-inventory.md`):
[wshobson/agents](https://github.com/wshobson/agents),
[ludo-technologies/python-best-practices](https://github.com/ludo-technologies/python-best-practices),
[astral-sh/ruff](https://github.com/astral-sh/ruff),
[astral-sh/ruff-pre-commit](https://github.com/astral-sh/ruff-pre-commit),
[trailofbits/skills](https://github.com/trailofbits/skills).
Nothing is copied wholesale; items are distilled into this harness. Tags:
`[RUFF]` enforced by ruff config, `[AST-GREP]` enforced by a YAML rule, `[SKILL]` distilled into the
skill/references, `[DESCARTADO]` discarded (reason given).

| Source (relative) | Topic | Tag | Where / reason |
|---|---|---|---|
| `ruff/` (docs, rule list) | Lint rule selection, per-file ignores, formatter | [RUFF] | `configs/ruff/ruff.toml`, validated against installed ruff |
| `ruff-pre-commit/` | Hook ids `ruff-check`, `ruff-format` (v0.17.8) | [RUFF] | `templates/.pre-commit-config.yaml`, `templates/prek.toml` |
| `python-best-practices/skills/tooling` | ruff / uv / pytest tooling | [SKILL] | `references/modern-tooling-uv.md` (mypy/pyscn dropped: ty chosen) |
| `skills/plugins/modern-python` | uv + ruff + ty project setup | [SKILL] | `references/modern-tooling-uv.md`, templates. Its `hooks/hooks.json` is [DESCARTADO] (shell scripts) |
| `agents/plugins/python-development/skills/uv-package-manager` | uv usage | [SKILL] | `references/modern-tooling-uv.md` |
| `python-best-practices/skills/coding-standards` | Error handling, general style | [SKILL] | Core skill (behavioural parts only); style parts [RUFF] |
| `agents/plugins/python-development/skills/python-code-style` | Naming/format/imports/docs | [RUFF] + [SKILL] | Formatting/linting handled by ruff; descriptive naming, import organization & absolute imports, docstring `Attributes:`/`Example:`, and `README`/`CHANGELOG` conventions distilled into `SKILL.md` and `rules/AGENTS.md` (`120`-char lines, `mypy`/`pyright`, and single-line docstrings discarded) |
| `agents/plugins/python-development/skills/python-error-handling` | Exceptions, validation | [SKILL] | Core skill "Errors" |
| `agents/plugins/python-development/skills/python-resilience` | Retry/backoff | [SKILL] | `references/extraction-scraping.md` (jitter, Retry-After) |
| `agents/plugins/python-development/skills/python-observability` | Logging | [SKILL] | Core skill "Logging" + `templates/logging_setup.py.template` |
| `agents/plugins/python-development/skills/python-configuration` | Typed settings | [SKILL] | `references/apis-backend.md` (pydantic-settings) |
| `agents/plugins/python-development/skills/async-python-patterns` | asyncio | [SKILL] | `references/apis-backend.md` (no blocking I/O) |
| `agents/plugins/python-development/skills/python-testing-patterns` | pytest | [SKILL] | `references/testing-pytest.md` |
| `python-best-practices/skills/testing` | pytest | [SKILL] | `references/testing-pytest.md` |
| `agents/plugins/python-development/skills/python-type-safety` | Typing | [SKILL] | Core skill (type hints); checker is `ty` |
| `python-best-practices/skills/data-science` | pandas/numpy | [SKILL] | `references/data-eng-science.md`; `PD`/`NPY` rules [RUFF] |
| `agents/plugins/data-engineering/skills/spark-optimization` | Spark | [SKILL] | `references/data-eng-science.md` |
| `agents/plugins/data-engineering/skills/data-quality-frameworks` | Data quality | [DESCARTADO] | Source files truncated (SKILL.md, references/details.md) |
| `agents/plugins/data-engineering/skills/{airflow-dag-patterns,dbt-transformation-patterns}` | Orchestration/dbt | [DESCARTADO] | Out of scope for personal Python stack |
| `python-best-practices/skills/web-application` | FastAPI | [SKILL] | `references/apis-backend.md`; B008 allow-list [RUFF] |
| `agents/plugins/api-scaffolding/skills/fastapi-templates` | FastAPI scaffolds | [SKILL] | `references/apis-backend.md` (patterns only, no templates copied) |
| `agents/plugins/python-development/skills/{python-packaging,python-project-structure}` | Layout | [SKILL] | Core skill "Decide the shape first" |
| `agents/plugins/python-development/skills/{python-performance-optimization,python-background-jobs,python-resource-management,python-design-patterns,python-anti-patterns}` | Misc | [DESCARTADO] | Generic; low marginal value over ruff `PERF`/`SIM`/`B` |
| (own convention) money as float | Decimal/cents | [AST-GREP] | `no-float-for-currency` |
| (own convention) HTTP timeouts | requests/httpx | [AST-GREP] | `http-client-explicit-timeout` |
| (own convention) Windows encoding | `open()` | [AST-GREP] | `open-explicit-encoding` |
| `ruff/.agents/skills/*ty*` | Contributing to ty/ruff | [DESCARTADO] | Maintainer workflows, not user conventions |
| `skills/plugins/{devcontainer-setup,migrate-orjson-to-meteorjson,testing-handbook-skills}` | Niche | [DESCARTADO] | Out of scope |
| `agents/plugins/{protect-mcp,review-agent-governance}/hooks/hooks.json`, `skills/plugins/{fp-check,gh-cli,modern-python}/hooks/hooks.json` | Hooks | [DESCARTADO] | Shell scripts / `prompt` hooks; own hook is `hooks/ruff_post_edit.py` |
| `.git`, `target`, `node_modules` | Build/VCS | [DESCARTADO] | Excluded from audit |

Security review of anything adopted: no dynamic `!` commands, network calls or environment reads were imported.
