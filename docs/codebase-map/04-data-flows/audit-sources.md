# Flow 3 — Audit External Sources

Archetype strategy: CLI command execution / data pipeline trace (read-only walk → classify/flag → Markdown report).

```mermaid
flowchart LR
    CLI["python scripts/audit_sources.py"] --> Validate["Check root.is_dir()"]
    Validate --> Walk["iter_files(root)\nprune .git, target, node_modules\nskip junctions"]
    Walk --> Scan["scan(root) -> Report\ncounts, hooks.json, truncated skills,\nSKILL.md + PYTHON_HINT filter"]
    Scan --> Check{"scanned > 0?"}
    Check -- "No" --> Fail["log.error + exit 1"]
    Check -- "Yes" --> Render["render(root, report)"]
    Render -- "--dry-run" --> Stdout["print(text)"]
    Render -- "default" --> Write["write docs/audit-inventory.md (UTF-8, LF)"]
```

## Trigger

- Developer runs `python scripts/audit_sources.py` (with optional `--source`, `--output`, `--dry-run`).
- Tests invoke `audit.scan()` and `audit.main()` (`tests/test_installer_and_audit.py:122-153`).

## Path — [CONFIRMED unless labelled]

1. `main()` parses `--source` (default `C:\Repos\clones-forks\Code Best Practices`), `--output` (default `docs/audit-inventory.md`), and `--dry-run` (`scripts/audit_sources.py:21-22,205-213`).
2. Resolves `--source` and returns `1` if it is not a directory (`scripts/audit_sources.py:215-218`).
3. `iter_files(root)` performs an iterative stack-based walk, pruning `PRUNE_DIRS = frozenset({".git", "target", "node_modules"})` and skipping junctions (`scripts/audit_sources.py:23,55-76`).
4. `scan(root)` accumulates into a `Report` dataclass (`scripts/audit_sources.py:33-52,101-131`):
   - total files scanned, counts by top-level directory, counts by lowercase extension;
   - flags every `hooks.json` path;
   - flags `SKILL.md` / `details.md` under `agents/plugins/data-engineering/skills/data-quality-frameworks` as truncated;
   - parses YAML frontmatter `description:` (truncated to 140 chars) from every `SKILL.md` and collects those matching `PYTHON_HINT` regex (`scripts/audit_sources.py:24-27,79-98`).
5. Returns `1` if `report.scanned == 0` (`scripts/audit_sources.py:220-222`).
6. `render(root, report)` formats a Markdown document (`scripts/audit_sources.py:134-187`).
7. If `--dry-run`, prints to stdout; otherwise writes UTF-8 with LF newlines to `--output` (`scripts/audit_sources.py:224-229`).

## Data touched

| Value | Where it is stored | Which flow writes it |
| --- | --- | --- |
| External source tree | `C:\Repos\clones-forks\Code Best Practices` (default) | External (read-only here) |
| Audit inventory | `docs/audit-inventory.md` (default) | `audit_sources.py` |

## Failure modes — [CONFIRMED from code, not observed]

| Failure | What the code does | What the user sees |
| --- | --- | --- |
| Missing `--source` directory | Logs error and returns `1` (`scripts/audit_sources.py:216-218`) | Error log, exit `1` |
| Zero files scanned | Logs error and returns `1` (`scripts/audit_sources.py:220-222`) | Error log, exit `1`; output file not created |
| Unreadable subdirectory | Logs warning and continues (`scripts/audit_sources.py:67-69`) | Warning log; scan proceeds |
| Unreadable `SKILL.md` | Catches `OSError`, returns `""` description (`scripts/audit_sources.py:89-92`) | Skill listed with empty description |

## What is NOT in this flow

- Never writes to or modifies the external `--source` directory.
- Does not import or copy any upstream files; curation is recorded manually in `docs/curation-matrix.md`.

## Observations — [INFERRED, not verified at runtime]

- The `TRUNCATED_SKILL` tuple (`scripts/audit_sources.py:29`) is hardcoded to one known-truncated upstream skill rather than detecting truncation heuristically.

## Where the trace stops

Ends after writing `docs/audit-inventory.md` (or printing to stdout in `--dry-run` mode).
