# Open Questions

## Confirmed unknowns

- **Runtime hook behavior on `ruff` timeout >15s**: `hooks/ruff_post_edit.py:95` sets `timeout=12` per `ruff` call (up to 24s total), while `hooks.json:10` and `hooks/hooks.json:10` set `timeout: 15`. Behavior when an agent kills the hook mid-format is not tested.
- **External `ast-grep` execution**: `README.md:56` documents `ast-grep test --config configs/ast-grep/sgconfig.yml --skip-snapshot-tests`, but `ast-grep` tests were not run during this map generation.

## Questions for the developer

- Should `hooks/ruff_post_edit.py` lower its per-subprocess timeout (e.g., to 6s) or raise the hook timeout in `hooks.json` / `hooks/hooks.json` so two sequential `ruff` calls cannot exceed the outer timeout?
- Should `scripts/install_harness.py` also check/warn if `ruff` is missing from `PATH` during installation?

## What was not explored

- `skills/python-personal-standards/references/*.md` (5 reference documents) were confirmed to exist and be linked by `tests/test_skills_and_rules.py:10-40`, but not read line by line.
- `templates/*` (7 template files) were listed during reconnaissance but not read in full.
- `docs/audit-inventory.md` was not read in full (generated output of `scripts/audit_sources.py`).
- `configs/ast-grep/tests/*` and `__snapshots__/` were not read in full.
- Runtime execution of `pytest`, `ruff`, `ty`, and `ast-grep` was skipped because `codebase-map` is a read-only analysis task.
