# System Architecture

`rqn-python-harness` is a local, stdlib-only multi-agent harness with no server, database, or runtime network layer. It operates across two planes: **installation/curation** (developer-invoked CLIs) and **agent runtime** (hooks, rules, and on-demand skills loaded by coding agents).

```mermaid
flowchart TD
    subgraph Repo["rqn-python-harness repository"]
        Manifests["Plugin Manifests\nplugin.json, .claude-plugin/plugin.json"]
        HookCfg["Hook Registries\nhooks.json, hooks/hooks.json"]
        Hook["hooks/ruff_post_edit.py"]
        Installer["scripts/install_harness.py"]
        Auditor["scripts/audit_sources.py"]
        Configs["Static Analysis Configs\nconfigs/ruff, configs/ty, configs/ast-grep"]
        Skill["skills/python-personal-standards/\nSKILL.md + 5 references"]
        Rules["rules/AGENTS.md"]
        Templates["templates/"]
        Docs["docs/\naudit-inventory.md, curation-matrix.md"]
    end

    ExtSrc["External Reference Repos\n(read-only, not vendored)"]
    RuffCLI["ruff CLI (PATH)"]

    subgraph Machine["User Machine Targets"]
        AppData["%APPDATA%/ruff/ruff.toml"]
        AG["Antigravity\n~/.gemini/config/plugins/rqn-python-harness"]
        CC["Claude Code\n~/.claude/skills, hooks, settings.json"]
        Other["Opt-in Agents\n~/.codex/skills, ~/.agents/skills"]
    end

    Auditor -- "read-only scan" --> ExtSrc
    Auditor -- "writes" --> Docs

    Installer -- "copy + backup" --> AppData
    Installer -- "copy / junction / print snippet" --> AG
    Installer -- "copy skill, hook + merge JSON" --> CC
    Installer -- "opt-in copy / junction" --> Other

    Installer -. "sources" .-> Configs
    Installer -. "sources" .-> Skill
    Installer -. "sources" .-> Hook

    AG -- "PostToolUse JSON (stdin)" --> Hook
    CC -- "PostToolUse JSON (stdin)" --> Hook
    Hook -- "subprocess: check --fix, format" --> RuffCLI
    RuffCLI -. "reads baseline or project config" .-> AppData
```

## Architectural layers

1. **Manifests & hook wiring (`plugin.json`, `hooks.json`, `.claude-plugin/plugin.json`, `hooks/hooks.json`)**: Declare plugin metadata and map agent-specific edit tool names (`write_file|edit_file` vs `Write|Edit|MultiEdit|NotebookEdit`) to `hooks/ruff_post_edit.py` with a 15-second timeout.
2. **Runtime hook (`hooks/ruff_post_edit.py`)**: Stateless stdin→stdout JSON filter. Extracts the edited path from either Antigravity or Claude Code payloads, checks file suffix (`.py`, `.pyi`, `.ipynb`), runs `ruff check --fix` and `ruff format`, prints diagnostics to stderr, and always emits `{}` with exit code `0`.
3. **Management CLIs (`scripts/install_harness.py`, `scripts/audit_sources.py`)**:
   - `install_harness.py` deploys artifacts to user-level directories with `--dry-run`, `--uninstall`, `--mode {copy,junction,plugins-json}`, and `--target` selection.
   - `audit_sources.py` performs a read-only walk over an external reference directory and outputs `docs/audit-inventory.md`.
4. **Declarative standards (`configs/`, `rules/AGENTS.md`, `skills/python-personal-standards/`, `templates/`)**: Static configuration and Markdown instructions consumed by Ruff, `ty`, `ast-grep`, and coding agents.
5. **Verification suite (`tests/`)**: `pytest` suite validating hook behavior, installer idempotency/backups/junctions, auditor flags/exit codes, Ruff config integrity, plugin manifests, and the repository's own multi-line docstring standard.
