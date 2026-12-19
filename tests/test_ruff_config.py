from __future__ import annotations

import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
RUFF_TOML = ROOT / "configs" / "ruff" / "ruff.toml"
ruff = shutil.which("ruff")


def load() -> dict:
    return tomllib.loads(RUFF_TOML.read_text(encoding="utf-8"))


def test_core_settings():
    cfg = load()
    assert cfg["line-length"] == 100
    assert cfg["target-version"] == "py312"
    assert cfg["format"]["quote-style"] == "double"
    assert cfg["format"]["docstring-code-format"] is True


def test_selected_and_ignored_rules():
    lint = load()["lint"]
    for code in ("E", "F", "I", "UP", "B", "SIM", "PTH", "DTZ", "S", "FAST", "RUF", "PT"):
        assert code in lint["select"]
    assert set(lint["ignore"]) == {"E501", "S105", "S603", "S607"}
    assert "PD901" not in lint["select"] + lint["ignore"]
    assert "B008" not in lint["ignore"]


def test_bugbear_immutable_calls():
    calls = load()["lint"]["flake8-bugbear"]["extend-immutable-calls"]
    assert "fastapi.Depends" in calls
    assert "typer.Option" in calls


def test_per_file_globs_are_unanchored():
    globs = load()["lint"]["per-file-ignores"]
    assert all(g.startswith("**/") for g in globs)


@pytest.mark.skipif(ruff is None, reason="ruff not installed")
def test_ruff_accepts_config(tmp_path):
    assert ruff
    sample = tmp_path / "ok.py"
    sample.write_text('"""Doc."""\n\nVALUE = 1\n', encoding="utf-8")
    result = subprocess.run(
        [ruff, "check", "--config", str(RUFF_TOML), str(sample)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.skipif(ruff is None, reason="ruff not installed")
def test_ruff_flags_expected_issue(tmp_path):
    assert ruff
    sample = tmp_path / "bad.py"
    sample.write_text("import os\n", encoding="utf-8")
    result = subprocess.run(
        [ruff, "check", "--config", str(RUFF_TOML), str(sample)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert "F401" in result.stdout
