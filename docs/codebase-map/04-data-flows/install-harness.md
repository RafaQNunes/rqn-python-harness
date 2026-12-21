# Flow 2 — Install / Uninstall Harness

Archetype strategy: CLI command execution trace (argument parsing → target dispatch → filesystem side effects).

```mermaid
flowchart TD
    CLI["python scripts/install_harness.py"] --> Parse["build_parser().parse_args()"]
    Parse --> Resolve["resolve_targets()\n'all' -> ruff, antigravity, claude"]
    Resolve --> Loop{"For each target"}

    Loop -- "ruff" --> Ruff["install_ruff / uninstall_ruff\n%APPDATA%/ruff/ruff.toml"]
    Loop -- "antigravity" --> AG["install_antigravity / uninstall_antigravity\n~/.gemini/config/plugins/rqn-python-harness"]
    Loop -- "claude" --> CC["install_claude / uninstall_claude\nskill + hook script + settings.json merge"]
    Loop -- "codex | agents" --> Opt["install_skill / uninstall_skill\n~/.<target>/skills/python-personal-standards"]

    Ruff --> Exit["return 0 (or 1 on caught error)"]
    AG --> Exit
    CC --> Exit
    Opt --> Exit
```

## Trigger

- User runs `python scripts/install_harness.py` (with optional `--mode`, `--target`, `--dry-run`, `--uninstall`, `--home`, `--appdata`).
- Automated tests invoke `inst.main(...)` (`tests/test_installer_and_audit.py:24-119`).

## Path — [CONFIRMED unless labelled]

1. `main()` builds CLI parser via `build_parser()` with choices `--mode {copy,junction,plugins-json}` (default `copy`) and `--target {all,ruff,antigravity,claude,codex,agents}` (default `["all"]`) (`scripts/install_harness.py:598-624`).
2. Constructs frozen `Ctx(home, appdata, dry_run, mode)` (`scripts/install_harness.py:48-66,641-646`).
3. `resolve_targets()` expands `"all"` to `DEFAULT_TARGETS = ("ruff", "antigravity", "claude")`; otherwise deduplicates preserving order (`scripts/install_harness.py:44,581-595`). `codex` and `agents` are opt-in.
4. `run()` dispatches each target (`scripts/install_harness.py:554-578`):
   - **`ruff`**: `install_ruff()` compares `configs/ruff/ruff.toml` with `<appdata>/ruff/ruff.toml`; if identical, skips. If differing, backs up to `ruff.toml.bak-%Y%m%d-%H%M%S` and copies (`scripts/install_harness.py:211-235`). `uninstall_ruff()` deletes only if byte-for-byte identical to the baseline (`scripts/install_harness.py:238-253`).
   - **`antigravity`**: In `plugins-json` mode, prints JSON snippet and writes nothing (never edits `~/.gemini/config/config.json`) (`scripts/install_harness.py:276-291`). Otherwise calls `install_dir(ctx, ctx.repo, plugin_dest(ctx))`.
   - **`claude`**: Copies skill dir via `install_dir()`, copies `hooks/ruff_post_edit.py` to `~/.claude/hooks/rqn-python-harness/ruff_post_edit.py`, loads `~/.claude/settings.json`, runs `merge_hook()` (idempotent replacement keyed by `HOOK_MARKER = "rqn-python-harness"`), and writes JSON with backup on change (`scripts/install_harness.py:390-549`).
   - **`codex` / `agents`**: Calls `install_skill()` / `uninstall_skill()` under `~/.codex/skills/` or `~/.agents/skills/` (`scripts/install_harness.py:576-578`).
5. `install_dir()` guards `dest.name in {PLUGIN_NAME, SKILL_NAME}` (`scripts/install_harness.py:160-161`). In `junction` mode, creates a Windows junction via `cmd /c mklink /J` (or POSIX symlink). In `copy` mode, removes existing target and calls `shutil.copytree` ignoring `.git`, `__pycache__`, `.pytest_cache`, `.ruff_cache`, `.venv`, `.ty_cache`, `*.pyc` (`scripts/install_harness.py:41-43,163-178`).
6. `remove_path()` checks `is_link()` (`is_junction()` or `is_symlink()`) and unlinks without recursing into the target (`scripts/install_harness.py:85-124`).
7. Caught `(OSError, RuntimeError, ValueError, subprocess.CalledProcessError)` print `error: <err>` to stderr and return `1`; otherwise returns `0` (`scripts/install_harness.py:647-652`).

## Data touched

| Value | Where it is stored | Which flow writes it |
| --- | --- | --- |
| User Ruff baseline | `<appdata>/ruff/ruff.toml` (+ `.bak-*`) | `install_ruff` / `uninstall_ruff` |
| Antigravity plugin | `<home>/.gemini/config/plugins/rqn-python-harness` | `install_antigravity` / `uninstall_antigravity` |
| Claude skill | `<home>/.claude/skills/python-personal-standards` | `install_claude` / `uninstall_claude` |
| Claude hook script | `<home>/.claude/hooks/rqn-python-harness/ruff_post_edit.py` | `install_claude` / `uninstall_claude` |
| Claude settings | `<home>/.claude/settings.json` (+ `.bak-*`) | `install_claude` / `uninstall_claude` |
| Optional agent skills | `<home>/.codex/skills/...`, `<home>/.agents/skills/...` | `install_skill` / `uninstall_skill` |

## Failure modes — [CONFIRMED from code, not observed]

| Failure | What the code does | What the user sees |
| --- | --- | --- |
| Unexpected `dest.name` in `install_dir()` | Raises `ValueError` (`scripts/install_harness.py:160-161`) | `error: refusing to manage unexpected destination: ...` on stderr, exit `1` |
| Invalid JSON or unreadable `settings.json` | `load_settings()` raises `RuntimeError` (`scripts/install_harness.py:482-507`) | Error message on stderr, exit `1`; file untouched |
| Non-object JSON in `settings.json` | Raises `RuntimeError("settings file ... must contain a JSON object")` (`scripts/install_harness.py:505-506`) | Error message on stderr, exit `1` |
| `mklink /J` fails | `subprocess.run(..., check=True)` raises `CalledProcessError` (`scripts/install_harness.py:135-140`) | Error message on stderr, exit `1` |
| Differing `ruff.toml` on `--uninstall` | Skips deletion (`scripts/install_harness.py:251-252`) | Message `leaving <dest> (differs from harness baseline)`, exit `0` |

## What is NOT in this flow

- Never edits `~/.gemini/config/config.json`.
- Does not install `ruff`, `ty`, `uv`, or `ast-grep-cli`.
- Does not install `configs/ty/ty.toml`, `configs/ast-grep/`, or `templates/` into user directories.

## Observations — [INFERRED, not verified at runtime]

- `install_dir()` uses `remove_path()` before `shutil.copytree()` in `copy` mode, so an interrupted copy leaves the target missing rather than atomically swapped.

## Where the trace stops

Ends at local filesystem operations (`shutil`, `Path`, `mklink /J`) and stdout/stderr output.
