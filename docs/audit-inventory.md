# Audit inventory

Sources (upstream, read-only):
- [wshobson/agents](https://github.com/wshobson/agents)
- [ludo-technologies/python-best-practices](https://github.com/ludo-technologies/python-best-practices)
- [astral-sh/ruff](https://github.com/astral-sh/ruff)
- [astral-sh/ruff-pre-commit](https://github.com/astral-sh/ruff-pre-commit)
- [trailofbits/skills](https://github.com/trailofbits/skills)
Files scanned: **12402** (excluded dirs: .git, node_modules, target)
SKILL.md files: **297**; python/data-related candidates: **40**

## Files per top-level directory

| Directory | Files |
|---|---|
| `agents` | 1245 |
| `python-best-practices` | 112 |
| `ruff` | 9370 |
| `ruff-pre-commit` | 12 |
| `skills` | 1663 |

## Top file extensions

| Extension | Files |
|---|---|
| `.md` | 3252 |
| `.snap` | 2220 |
| `.py` | 2218 |
| `.rs` | 2069 |
| `.pyi` | 794 |
| `.json` | 531 |
| `.expect` | 209 |
| `.toml` | 173 |
| `.svg` | 152 |
| `.yaml` | 134 |
| `.sh` | 95 |
| `.lock` | 88 |
| `(none)` | 77 |
| `.txt` | 54 |
| `.yml` | 54 |

## Flagged: hooks.json (NOT imported: shell scripts / `prompt` hooks)

- `agents/plugins/protect-mcp/hooks/hooks.json`
- `agents/plugins/review-agent-governance/hooks/hooks.json`
- `skills/plugins/fp-check/hooks/hooks.json`
- `skills/plugins/gh-cli/hooks/hooks.json`
- `skills/plugins/modern-python/hooks/hooks.json`

## Flagged: truncated content (NOT imported)

- `agents/plugins/data-engineering/skills/data-quality-frameworks/SKILL.md`
- `agents/plugins/data-engineering/skills/data-quality-frameworks/references/details.md`

## Python / data related skill candidates

| Path | Description |
|---|---|
| `agents/plugins/api-scaffolding/skills/fastapi-templates/SKILL.md` | Create production-ready FastAPI projects with async patterns, dependency injection, and comprehensive error handling. Use when building new  |
| `agents/plugins/backend-development/skills/temporal-python-testing/SKILL.md` | Test Temporal workflows with pytest, time-skipping, and mocking strategies. Covers unit testing, integration testing, replay testing, and lo |
| `agents/plugins/business-analytics/skills/data-storytelling/SKILL.md` | Transform data into compelling narratives using visualization, context, and persuasive structure. Use when presenting analytics to stakehold |
| `agents/plugins/data-engineering/skills/airflow-dag-patterns/SKILL.md` | Build production Apache Airflow DAGs with best practices for operators, sensors, testing, and deployment. Use when creating data pipelines,  |
| `agents/plugins/data-engineering/skills/data-quality-frameworks/SKILL.md` | Implement data quality validation with Great Expectations, dbt tests, and data contracts. Use when building data quality pipelines, implemen |
| `agents/plugins/data-engineering/skills/dbt-transformation-patterns/SKILL.md` | Master dbt (data build tool) for analytics engineering with model organization, testing, documentation, and incremental strategies. Use when |
| `agents/plugins/data-engineering/skills/spark-optimization/SKILL.md` | Optimize Apache Spark jobs with partitioning, caching, shuffle optimization, and memory tuning. Use when improving Spark performance, debugg |
| `agents/plugins/game-development/skills/unity-ecs-patterns/SKILL.md` | Master Unity ECS (Entity Component System) with DOTS, Jobs, and Burst for high-performance game development. Use when building data-oriented |
| `agents/plugins/hr-legal-compliance/skills/gdpr-data-handling/SKILL.md` | Implement GDPR-compliant data handling with consent management, data subject rights, and privacy by design. Use when building systems that p |
| `agents/plugins/python-development/skills/async-python-patterns/SKILL.md` | Master Python asyncio, concurrent programming, and async/await patterns for high-performance applications. Use when building async APIs, con |
| `agents/plugins/python-development/skills/python-anti-patterns/SKILL.md` | Use this skill when reviewing Python code for common anti-patterns to avoid. Use as a checklist when reviewing code, before finalizing imple |
| `agents/plugins/python-development/skills/python-background-jobs/SKILL.md` | Python background job patterns including task queues, workers, and event-driven architecture. Use when implementing async task processing, j |
| `agents/plugins/python-development/skills/python-code-style/SKILL.md` | Python code style, linting, formatting, naming conventions, and documentation standards. Use when writing new code, reviewing style, configu |
| `agents/plugins/python-development/skills/python-configuration/SKILL.md` | Python configuration management via environment variables and typed settings. Use when externalizing config, setting up pydantic-settings, m |
| `agents/plugins/python-development/skills/python-design-patterns/SKILL.md` | Python design patterns including KISS, Separation of Concerns, Single Responsibility, and composition over inheritance. Use this skill when  |
| `agents/plugins/python-development/skills/python-error-handling/SKILL.md` | Python error handling patterns including input validation, exception hierarchies, and partial failure handling. Use when implementing valida |
| `agents/plugins/python-development/skills/python-observability/SKILL.md` | Python observability patterns including structured logging, metrics, and distributed tracing. Use when adding logging, implementing metrics  |
| `agents/plugins/python-development/skills/python-packaging/SKILL.md` | Create distributable Python packages with proper project structure, setup.py/pyproject.toml, and publishing to PyPI. Use when packaging Pyth |
| `agents/plugins/python-development/skills/python-performance-optimization/SKILL.md` | Profile and optimize Python code using cProfile, memory profilers, and performance best practices. Use when debugging slow Python code, opti |
| `agents/plugins/python-development/skills/python-project-structure/SKILL.md` | Python project organization, module architecture, and public API design. Use when setting up new projects, organizing modules, defining publ |
| `agents/plugins/python-development/skills/python-resilience/SKILL.md` | Python resilience patterns including automatic retries, exponential backoff, timeouts, and fault-tolerant decorators. Use when adding retry  |
| `agents/plugins/python-development/skills/python-resource-management/SKILL.md` | Python resource management with context managers, cleanup patterns, and streaming. Use when managing connections, file handles, implementing |
| `agents/plugins/python-development/skills/python-testing-patterns/SKILL.md` | Implement comprehensive testing strategies with pytest, fixtures, mocking, and test-driven development. Use when writing Python tests, setti |
| `agents/plugins/python-development/skills/python-type-safety/SKILL.md` | Python type safety with type hints, generics, protocols, and strict type checking. Use when adding type annotations, implementing generic cl |
| `agents/plugins/python-development/skills/uv-package-manager/SKILL.md` | Master the uv package manager for fast Python dependency management, virtual environments, and modern Python project workflows. Use when set |
| `python-best-practices/skills/coding-standards/SKILL.md` | Python coding standards and best practices covering error handling, performance optimization, async patterns, SOLID design principles, docum |
| `python-best-practices/skills/data-science/SKILL.md` | NumPy and pandas best practices for data science and ML code covering vectorization, DataFrame indexing and mutation under Copy-on-Write, dt |
| `python-best-practices/skills/testing/SKILL.md` | Python test-writing best practices covering test structure, fixtures, parametrization, and mocking with pytest. Use when writing, reviewing, |
| `python-best-practices/skills/tooling/SKILL.md` | Python development tooling configuration and best practices for ruff, mypy, pytest, pyscn, and uv. Use when setting up a Python project, con |
| `python-best-practices/skills/web-application/SKILL.md` | FastAPI web application best practices covering authentication and authorization, SQLAlchemy 2.0 async sessions, transactions, eager loading |
| `ruff/.agents/skills/minimizing-ty-ecosystem-changes/SKILL.md` | Use when a user says "minimize this ty ecosystem change", "reproduce this ecosystem result", "investigate a primer difference", "investigate |
| `ruff/.agents/skills/review-ty-changes/SKILL.md` | Review ty changes in astral-sh/ruff, including pull requests and local changes just written by a user or an agent. Use when asked to review, |
| `ruff/.agents/skills/summarise-ecosystem-results/SKILL.md` | Use when a user says "summarise ecosystem results", "summarize this ty ecosystem report", "what changed in this ecosystem run?", or asks to  |
| `ruff/.agents/skills/triage-ty-issue/SKILL.md` | Triage an astral-sh/ty GitHub issue identified by issue number or URL. Use when asked to investigate, classify, or triage a ty bug report, f |
| `ruff/.agents/skills/ty-diagnostics/SKILL.md` | Use when a user says "add a ty rule", "add a ty diagnostic", "write this new ty diagnostic", "change a ty error message", "review ty diagnos |
| `ruff/.agents/skills/wobbling-ty-constraint-order/SKILL.md` | > |
| `skills/plugins/devcontainer-setup/skills/devcontainer-setup/SKILL.md` | Creates devcontainers with Claude Code, language-specific tooling (Python/Node/Rust/Go), and persistent volumes. Use when adding devcontaine |
| `skills/plugins/migrate-orjson-to-meteorjson/skills/migrate-orjson-to-meteorjson/SKILL.md` | Migrates direct Python uses of orjson to meteorjson and identifies packages that still require orjson. Use when implementing or reviewing th |
| `skills/plugins/modern-python/skills/modern-python/SKILL.md` | Configures Python projects with modern tooling (uv, ruff, ty). Use when creating projects, writing standalone scripts, or migrating from pip |
| `skills/plugins/testing-handbook-skills/skills/atheris/SKILL.md` | Sets up and runs Atheris, the coverage-guided Python fuzzer built on libFuzzer. Covers TestOneInput harnesses, FuzzedDataProvider, instrumen |
