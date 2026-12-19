from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "python-personal-standards"
REFERENCES = {
    "data-eng-science.md",
    "extraction-scraping.md",
    "apis-backend.md",
    "testing-pytest.md",
    "modern-tooling-uv.md",
}
PLUGIN_FIELDS = {
    "name",
    "displayName",
    "version",
    "description",
    "author",
    "logo",
    "suggestedPrompts",
}


def test_skill_frontmatter_and_size():
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"---\nname: (\S+)\ndescription: (.+)\n---\n", text)
    assert match, "frontmatter missing"
    assert match.group(1) == "python-personal-standards"
    assert len(text.splitlines()) < 120


def test_skill_references_exist_and_are_linked():
    found = {p.name for p in (SKILL_DIR / "references").glob("*.md")}
    assert found == REFERENCES
    skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    for name in REFERENCES:
        assert f"references/{name}" in skill


def test_skill_encodes_key_conventions():
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    for needle in (
        "Decimal",
        "ArgumentDefaultsHelpFormatter",
        "typer",
        "logging_setup.py",
        "utf-8",
        "--dry-run",
        ".resolve()",
        "PEP 723",
        "usedforsecurity=False",
    ):
        assert needle in text, needle


def test_rules_agents_md():
    lines = (ROOT / "rules" / "AGENTS.md").read_text(encoding="utf-8").splitlines()
    assert len(lines) < 40
    assert any("ruff" in line and "after" in line for line in lines)


def test_plugin_json_only_valid_fields():
    data = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    assert set(data) <= PLUGIN_FIELDS
    assert data["name"] == "rqn-python-harness"
    assert len(data["suggestedPrompts"]) <= 3
    assert (ROOT / data["logo"]).is_file()


def test_hooks_json_shapes():
    ag = json.loads((ROOT / "hooks.json").read_text(encoding="utf-8"))["hooks"]["PostToolUse"][0]
    assert ag["matcher"] == "write_file|edit_file"
    assert ag["hooks"][0]["command"] == "python hooks/ruff_post_edit.py"
    assert ag["hooks"][0]["timeout"] == 15
    cc = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    entry = cc["hooks"]["PostToolUse"][0]
    assert entry["matcher"] == "Write|Edit|MultiEdit|NotebookEdit"
    command = entry["hooks"][0]["command"]
    assert "${CLAUDE_PLUGIN_ROOT}/hooks/ruff_post_edit.py" in command
    assert "\\" not in command


def test_claude_plugin_manifest():
    data = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert data["name"] == "rqn-python-harness"
