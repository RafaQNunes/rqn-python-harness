"""PostToolUse hook: run ruff fix + format on a Python file just written by an agent.

Works with Antigravity (toolCall.args.Path) and Claude Code (tool_input.file_path).
Contract: always prints ``{}`` to stdout and exits 0; diagnostics go to stderr only.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

SUFFIXES = {".py", ".pyi", ".ipynb"}
PATH_KEYS = ("file_path", "path", "notebook_path", "Path")


def extract_path(payload: dict) -> str | None:
    """Return the edited file path from either agent payload shape."""
    tool_call = payload.get("toolCall")
    if isinstance(tool_call, dict):
        args = tool_call.get("args")
        if isinstance(args, dict):
            for key in ("Path", "path", "file_path"):
                value = args.get(key)
                if isinstance(value, str) and value:
                    return value
    tool_input = payload.get("tool_input")
    if isinstance(tool_input, dict):
        for key in PATH_KEYS:
            value = tool_input.get(key)
            if isinstance(value, str) and value:
                return value
    return None


def resolve_target(payload: dict) -> Path | None:
    """Resolve the payload path to an existing Python-like file, or None."""
    raw = extract_path(payload)
    if not raw:
        return None
    path = Path(raw)
    if not path.is_absolute():
        cwd = payload.get("cwd")
        path = Path(cwd) / path if isinstance(cwd, str) and cwd else Path.cwd() / path
    if path.suffix.lower() not in SUFFIXES or not path.is_file():
        return None
    return path


def run_ruff(ruff: str, target: Path) -> None:
    for args in (
        ["check", "--fix", "--force-exclude", "--quiet", str(target)],
        ["format", "--force-exclude", "--quiet", str(target)],
    ):
        result = subprocess.run(
            [ruff, *args],
            cwd=target.parent,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=12,
            check=False,
        )
        output = (result.stdout + result.stderr).strip()
        if output:
            print(output, file=sys.stderr)


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        if isinstance(payload, dict) and not payload.get("error"):
            target = resolve_target(payload)
            ruff = shutil.which("ruff")
            if target is not None and ruff:
                run_ruff(ruff, target)
            elif target is not None:
                print("ruff not found on PATH; skipping", file=sys.stderr)
    except Exception as exc:  # noqa: BLE001 - hook must never fail the agent
        print(f"ruff_post_edit: {exc}", file=sys.stderr)
    print("{}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
