# Dependency Graph

Because all Python modules use only the standard library and there is no internal package (`src/`), coupling between Python files is minimal. Most relationships are **data/configuration references** rather than Python `import` statements.

```mermaid
flowchart LR
    pyproject["pyproject.toml"] -- "extends" --> ruff_toml["configs/ruff/ruff.toml"]
    sgconfig["configs/ast-grep/sgconfig.yml"] --> ag_rules["configs/ast-grep/rules/*.yml"]
    sgconfig --> ag_tests["configs/ast-grep/tests/*-test.yml"]

    ag_manifest["plugin.json"] --> logo["assets/logo.svg"]
    ag_hooks["hooks.json"] -- "invokes" --> hook_py["hooks/ruff_post_edit.py"]
    cc_manifest[".claude-plugin/plugin.json"] --> cc_hooks["hooks/hooks.json"]
    cc_manifest --> skill_dir["skills/python-personal-standards/"]
    cc_hooks -- "invokes" --> hook_py

    installer["scripts/install_harness.py"] -- "copies" --> ruff_toml
    installer -- "copies" --> hook_py
    installer -- "copies / junctions" --> skill_dir
    installer -- "copies / junctions" --> repo_root["Repository root (plugin)"]

    auditor["scripts/audit_sources.py"] -- "writes" --> inventory["docs/audit-inventory.md"]

    t_inst["tests/test_installer_and_audit.py"] -- "importlib.util" --> installer
    t_inst -- "importlib.util" --> auditor
    t_hook["tests/test_post_edit_hook.py"] -- "subprocess" --> hook_py
    t_ruff["tests/test_ruff_config.py"] -- "tomllib + subprocess ruff" --> ruff_toml
    t_skill["tests/test_skills_and_rules.py"] -- "ast / json / re" --> skill_dir
    t_skill --> ag_manifest
    t_skill --> ag_hooks
    t_skill --> cc_manifest
    t_skill --> cc_hooks
    t_skill --> rules["rules/AGENTS.md"]
    t_skill --> hook_py
    t_skill --> installer
    t_skill --> auditor
```

## Key observations

- **Zero circular dependencies** (`CONFIRMED`): none of the Python scripts or hooks import one another.
- **No `src/` package**: `scripts/` and `hooks/` are executed directly as scripts. Tests load `install_harness.py` and `audit_sources.py` via `importlib.util.spec_from_file_location` (`tests/test_installer_and_audit.py:13-20`) rather than standard package imports.
- **Most connected artifacts**:
  - `hooks/ruff_post_edit.py` is referenced by `hooks.json`, `hooks/hooks.json`, `scripts/install_harness.py`, `tests/test_post_edit_hook.py`, and `tests/test_skills_and_rules.py`.
  - `configs/ruff/ruff.toml` is referenced by `pyproject.toml`, `scripts/install_harness.py`, and `tests/test_ruff_config.py`.
- **Intentional duplication of per-file ignores**: `pyproject.toml:20-27` extends `configs/ruff/ruff.toml` and restates `per-file-ignores` with repo-relative paths because Ruff resolves extended config globs relative to the extended config's directory.
