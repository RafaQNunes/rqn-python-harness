# Flow 1 — Post-Edit Ruff Hook

Archetype strategy: CLI / hook execution trace (payload parsing → handler → subprocess side effects).

```mermaid
sequenceDiagram
    participant Agent as Antigravity / Claude Code
    participant Hook as hooks/ruff_post_edit.py
    participant Ruff as ruff CLI (PATH)
    participant FS as Edited Python File

    Agent->>Hook: PostToolUse JSON on stdin (timeout: 15s)
    Hook->>Hook: json.loads(stdin or "{}")
    Hook->>Hook: Check not payload.get("error")
    Hook->>Hook: resolve_target() -> extract_path()
    Hook->>FS: path.is_file() & suffix in {.py, .pyi, .ipynb}
    Hook->>Ruff: shutil.which("ruff")
    alt target exists and ruff found
        Hook->>Ruff: ruff check --fix --force-exclude --quiet <target> (timeout: 12s)
        Ruff->>FS: Auto-fix lint issues in place
        Hook->>Ruff: ruff format --force-exclude --quiet <target> (timeout: 12s)
        Ruff->>FS: Format file in place
        Hook-->>Agent: combined stdout+stderr forwarded to stderr (if non-empty)
    end
    Hook-->>Agent: stdout "{}" + exit code 0
```

## Trigger

- **Antigravity**: `PostToolUse` matcher `write_file|edit_file` invokes `python hooks/ruff_post_edit.py` with `timeout: 15` (`hooks.json:4-11`).
- **Claude Code**: `PostToolUse` matcher `Write|Edit|MultiEdit|NotebookEdit` invokes `python ${CLAUDE_PLUGIN_ROOT}/hooks/ruff_post_edit.py` with `timeout: 15` (`hooks/hooks.json:4-11`), or the installed copy command registered in `~/.claude/settings.json` by `scripts/install_harness.py:390-431`.
- **Tests**: `tests/test_post_edit_hook.py:16-28` invokes the script directly via `subprocess.run`.

## Path — [CONFIRMED unless labelled]

1. `main()` reads `sys.stdin.read() or "{}"` and parses it with `json.loads` (`hooks/ruff_post_edit.py:111`).
2. Checks `isinstance(payload, dict) and not payload.get("error")` (`hooks/ruff_post_edit.py:112`).
3. `resolve_target(payload)` calls `extract_path(payload)` (`hooks/ruff_post_edit.py:59`).
4. `extract_path(payload)` inspects:
   - Antigravity shape: `payload["toolCall"]["args"]` keys `("Path", "path", "file_path")` (`hooks/ruff_post_edit.py:32-39`).
   - Claude Code shape: `payload["tool_input"]` keys `("file_path", "path", "notebook_path", "Path")` (`hooks/ruff_post_edit.py:19,40-45`).
5. Relative paths are resolved against `payload["cwd"]` if it is a non-empty string, else `Path.cwd()` (`hooks/ruff_post_edit.py:63-65`).
6. Returns `None` unless `path.suffix.lower() in {".py", ".pyi", ".ipynb"}` and `path.is_file()` (`hooks/ruff_post_edit.py:18,66-68`).
7. Looks up `ruff` on `PATH` with `shutil.which("ruff")` (`hooks/ruff_post_edit.py:114`).
8. If both `target` and `ruff` exist, `run_ruff(ruff, target)` runs sequentially with `cwd=target.parent`, `timeout=12`, `encoding="utf-8"`, `errors="replace"`, `check=False` (`hooks/ruff_post_edit.py:85-100`):
   - `ruff check --fix --force-exclude --quiet <target>`
   - `ruff format --force-exclude --quiet <target>`
9. Any non-empty `stdout + stderr` from Ruff is printed to `sys.stderr` (`hooks/ruff_post_edit.py:98-100`).
10. Regardless of outcome, `main()` prints `"{}"` to `sys.stdout` and returns `0` (`hooks/ruff_post_edit.py:121-122`).

## Data touched

| Value | Where it is stored | Which flow writes it |
| --- | --- | --- |
| Hook JSON payload | `stdin` (ephemeral) | Calling agent (`write_file`, `edit_file`, `Write`, `Edit`, `MultiEdit`, `NotebookEdit`) |
| Target Python file (`.py`, `.pyi`, `.ipynb`) | Filesystem at resolved path | Calling agent, then modified in place by `ruff check --fix` and `ruff format` |
| Diagnostics | `stderr` (ephemeral) | `hooks/ruff_post_edit.py` |
| Hook response | `stdout` (`"{}"`) | `hooks/ruff_post_edit.py` |

## Failure modes — [CONFIRMED from code, not observed]

| Failure | What the code does | What the user sees |
| --- | --- | --- |
| Invalid JSON / non-dict / empty stdin | Caught by `except Exception` or `isinstance(payload, dict)` guard; prints `ruff_post_edit: <exc>` to stderr if JSON parsing throws | Empty `{}` on stdout, exit `0`; silent no-op for `[]`/`null`/empty string |
| `payload["error"]` is truthy | Skips processing (`hooks/ruff_post_edit.py:112`) | Silent no-op (`{}` on stdout, exit `0`) |
| Missing path, non-Python suffix, or nonexistent file | `resolve_target()` returns `None` (`hooks/ruff_post_edit.py:61,67`) | Silent no-op |
| `ruff` not on `PATH` | Prints `"ruff not found on PATH; skipping"` to stderr (`hooks/ruff_post_edit.py:117-118`) | File unchanged; warning only on stderr |
| `ruff` exits non-zero (e.g., unfixable lint error) | `check=False` ignores return code; forwards combined output to stderr (`hooks/ruff_post_edit.py:96-100`) | Diagnostics on stderr; hook still exits `0` |
| `ruff` exceeds 12s timeout | `subprocess.TimeoutExpired` caught by broad `except Exception`; prints to stderr (`hooks/ruff_post_edit.py:95,119-120`) | File may be partially fixed; hook still exits `0` |

## What is NOT in this flow

- No `ty check` or `ast-grep scan` is executed by the hook.
- No custom Ruff config path is passed (`--config` is not used); Ruff uses its own discovery order (project-local config or `%APPDATA%\ruff\ruff.toml`).
- No retries or backup files before formatting.

## Observations — [INFERRED, not verified at runtime]

- The two sequential `ruff` subprocesses each have `timeout=12` (`hooks/ruff_post_edit.py:95`), so worst-case runtime (24s) exceeds the 15s hook timeout configured in `hooks.json:10` and `hooks/hooks.json:10`. In practice `ruff` finishes in milliseconds, so this only matters under heavy load or stalled I/O.

## Where the trace stops

Inside the external `ruff` binary invoked via `subprocess.run` (`hooks/ruff_post_edit.py:89`).
