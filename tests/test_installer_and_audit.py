from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


inst = load("install_harness")
audit = load("audit_sources")


def args(tmp_path, *extra):
    return ["--home", str(tmp_path / "home"), "--appdata", str(tmp_path / "appdata"), *extra]


def test_ruff_install_backup_and_idempotent(tmp_path, capsys):
    dest = tmp_path / "appdata" / "ruff" / "ruff.toml"
    dest.parent.mkdir(parents=True)
    dest.write_text("line-length = 80\n", encoding="utf-8")
    assert inst.main(args(tmp_path, "--target", "ruff")) == 0
    assert dest.read_text(encoding="utf-8") == (ROOT / "configs/ruff/ruff.toml").read_text(
        encoding="utf-8"
    )
    assert len(list(dest.parent.glob("ruff.toml.bak-*"))) == 1
    inst.main(args(tmp_path, "--target", "ruff"))
    assert len(list(dest.parent.glob("ruff.toml.bak-*"))) == 1
    inst.main(args(tmp_path, "--target", "ruff", "--uninstall"))
    assert not dest.exists()


def test_dry_run_writes_nothing(tmp_path):
    inst.main(args(tmp_path, "--dry-run"))
    assert not (tmp_path / "home").exists()
    assert not (tmp_path / "appdata").exists()


def test_claude_merge_preserves_keys_and_is_idempotent(tmp_path):
    settings = tmp_path / "home" / ".claude" / "settings.json"
    settings.parent.mkdir(parents=True)
    original = {
        "theme": "dark",
        "hooks": {
            "PostToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "x"}]}]
        },
    }
    settings.write_text(json.dumps(original), encoding="utf-8")
    for _ in range(2):
        inst.main(args(tmp_path, "--target", "claude"))
    data = json.loads(settings.read_text(encoding="utf-8"))
    assert data["theme"] == "dark"
    post = data["hooks"]["PostToolUse"]
    assert post[0] == original["hooks"]["PostToolUse"][0]
    assert sum(inst.is_ours(e) for e in post) == 1
    assert (
        tmp_path / "home" / ".claude" / "skills" / "python-personal-standards" / "SKILL.md"
    ).is_file()
    inst.main(args(tmp_path, "--target", "claude", "--uninstall"))
    data = json.loads(settings.read_text(encoding="utf-8"))
    assert data == original


def test_antigravity_copy_then_uninstall(tmp_path):
    inst.main(args(tmp_path, "--target", "antigravity"))
    dest = tmp_path / "home" / ".gemini" / "config" / "plugins" / "rqn-python-harness"
    assert (dest / "plugin.json").is_file()
    assert not (dest / ".git").exists()
    inst.main(args(tmp_path, "--target", "antigravity", "--uninstall"))
    assert not dest.exists()


def test_copilot_skill_install_and_uninstall(tmp_path):
    assert inst.main(args(tmp_path, "--target", "copilot")) == 0
    dest = tmp_path / "home" / ".copilot" / "skills" / "python-personal-standards"
    assert (dest / "SKILL.md").is_file()
    assert inst.main(args(tmp_path, "--target", "copilot", "--uninstall")) == 0
    assert not dest.exists()


@pytest.mark.skipif(os.name != "nt", reason="junction test is Windows specific")
def test_junction_uninstall_keeps_source(tmp_path):
    inst.main(args(tmp_path, "--target", "antigravity", "--mode", "junction"))
    dest = tmp_path / "home" / ".gemini" / "config" / "plugins" / "rqn-python-harness"
    assert dest.is_junction()
    inst.main(args(tmp_path, "--target", "antigravity", "--uninstall"))
    assert not dest.exists()
    assert (ROOT / "plugin.json").is_file()


def test_plugins_json_mode_writes_nothing(tmp_path, capsys):
    inst.main(args(tmp_path, "--target", "antigravity", "--mode", "plugins-json"))
    assert "rqn-python-harness" in capsys.readouterr().out
    assert not (tmp_path / "home").exists()


def test_refuses_unexpected_destination(tmp_path):
    ctx = inst.Ctx(home=tmp_path, appdata=tmp_path)
    with pytest.raises(ValueError, match="unexpected destination"):
        inst.install_dir(ctx, ROOT, tmp_path / "somewhere-else")


def test_load_settings_handles_unreadable_and_invalid_json(tmp_path, monkeypatch, capsys):
    settings = tmp_path / "home" / ".claude" / "settings.json"
    settings.parent.mkdir(parents=True)
    settings.write_text("{not valid json", encoding="utf-8")
    assert inst.main(args(tmp_path, "--target", "claude")) == 1
    assert "invalid JSON" in capsys.readouterr().err

    def raise_perm(_path):
        raise PermissionError("access denied")

    monkeypatch.setattr(inst, "read_text", raise_perm)
    assert inst.main(args(tmp_path, "--target", "claude")) == 1
    assert "cannot read settings file" in capsys.readouterr().err


def test_audit_flags_and_excludes(tmp_path):
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "x.py").write_text("x", encoding="utf-8")
    plugin = (
        tmp_path / "agents" / "plugins" / "data-engineering" / "skills" / "data-quality-frameworks"
    )
    plugin.mkdir(parents=True)
    (plugin / "SKILL.md").write_text(
        "---\nname: dq\ndescription: python data\n---\n", encoding="utf-8"
    )
    hooks = tmp_path / "p" / "hooks"
    hooks.mkdir(parents=True)
    (hooks / "hooks.json").write_text("{}", encoding="utf-8")
    report = audit.scan(tmp_path)
    assert report.scanned == 2
    assert report.hooks == ["p/hooks/hooks.json"]
    assert len(report.truncated) == 1
    assert not any("node_modules" in t for t in report.truncated)


def test_audit_exit_codes(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    out = tmp_path / "out.md"
    assert audit.main(["--source", str(empty), "--output", str(out)]) == 1
    assert not out.exists()
    assert audit.main(["--source", str(tmp_path / "missing"), "--output", str(out)]) == 1
    (empty / "a.md").write_text("x", encoding="utf-8")
    assert audit.main(["--source", str(empty), "--output", str(out)]) == 0
    assert "Files scanned: **1**" in out.read_text(encoding="utf-8")
