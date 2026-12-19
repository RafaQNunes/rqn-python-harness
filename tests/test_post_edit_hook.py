from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HOOK = ROOT / "hooks" / "ruff_post_edit.py"
ruff = shutil.which("ruff")


def run_hook(payload: object, *, env_path: str | None = None):
    env = None
    if env_path is not None:
        import os

        env = {**os.environ, "PATH": env_path}
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=payload if isinstance(payload, str) else json.dumps(payload),
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def assert_silent_ok(result):
    assert result.returncode == 0
    assert result.stdout.strip() == "{}"


@pytest.mark.skipif(ruff is None, reason="ruff not installed")
def test_antigravity_payload_formats_file(tmp_path):
    f = tmp_path / "a.py"
    f.write_text("import os\nx = {'a':1}\n", encoding="utf-8")
    result = run_hook({"toolCall": {"name": "write_file", "args": {"Path": str(f)}}})
    assert_silent_ok(result)
    assert f.read_text(encoding="utf-8") == 'x = {"a": 1}\n'


@pytest.mark.skipif(ruff is None, reason="ruff not installed")
def test_claude_payload_relative_path_uses_cwd(tmp_path):
    f = tmp_path / "b.py"
    f.write_text("y = [1,2]\n", encoding="utf-8")
    result = run_hook({"tool_input": {"file_path": "b.py"}, "cwd": str(tmp_path)})
    assert_silent_ok(result)
    assert f.read_text(encoding="utf-8") == "y = [1, 2]\n"


@pytest.mark.skipif(ruff is None, reason="ruff not installed")
def test_error_payload_is_noop(tmp_path):
    f = tmp_path / "c.py"
    f.write_text("y = [1,2]\n", encoding="utf-8")
    result = run_hook({"error": "boom", "tool_input": {"file_path": str(f)}})
    assert_silent_ok(result)
    assert f.read_text(encoding="utf-8") == "y = [1,2]\n"


def test_non_python_file_ignored(tmp_path):
    f = tmp_path / "notes.txt"
    f.write_text("x=1", encoding="utf-8")
    assert_silent_ok(run_hook({"tool_input": {"file_path": str(f)}}))
    assert f.read_text(encoding="utf-8") == "x=1"


def test_missing_file_ignored(tmp_path):
    assert_silent_ok(run_hook({"tool_input": {"file_path": str(tmp_path / "nope.py")}}))


@pytest.mark.parametrize("payload", ["", "not json", "[]", "null"])
def test_garbage_input_still_returns_empty_object(payload):
    assert_silent_ok(run_hook(payload))


def test_ruff_missing_skips_gracefully(tmp_path):
    f = tmp_path / "d.py"
    f.write_text("y = [1,2]\n", encoding="utf-8")
    result = run_hook({"tool_input": {"file_path": str(f)}}, env_path=str(tmp_path))
    assert_silent_ok(result)
    assert f.read_text(encoding="utf-8") == "y = [1,2]\n"
