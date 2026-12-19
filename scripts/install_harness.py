"""Install, update or uninstall the rqn-python-harness on this machine.

Targets
  ruff         %APPDATA%/ruff/ruff.toml (backup when different)
  antigravity  ~/.gemini/config/plugins/rqn-python-harness (copy/junction/print snippet)
  claude       ~/.claude/skills/python-personal-standards + PostToolUse hook merged into
               ~/.claude/settings.json (idempotent, other keys preserved)
  codex        ~/.codex/skills/python-personal-standards      (opt-in, not part of "all")
  agents       ~/.agents/skills/python-personal-standards     (opt-in, not part of "all")
  all          ruff + antigravity + claude

Modes (apply to directory installs)
  copy          sync a real copy (default)
  junction      directory junction pointing at this repository
  plugins-json  print the plugins.json/config entry to add by hand; NEVER edits
                ~/.gemini/config/config.json

Junctions are never removed recursively: they are unlinked only.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

log = logging.getLogger("install_harness")

PLUGIN_NAME = "rqn-python-harness"
SKILL_NAME = "python-personal-standards"
HOOK_MARKER = PLUGIN_NAME
REPO_ROOT = Path(__file__).resolve().parent.parent
COPY_IGNORE = shutil.ignore_patterns(
    ".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".venv", ".ty_cache", "*.pyc"
)
DEFAULT_TARGETS = ("ruff", "antigravity", "claude")
ALL_TARGETS = (*DEFAULT_TARGETS, "codex", "agents")


@dataclass(frozen=True)
class Ctx:
    home: Path
    appdata: Path
    dry_run: bool = False
    mode: str = "copy"
    repo: Path = REPO_ROOT


def say(ctx: Ctx, message: str) -> None:
    print(f"{'[dry-run] ' if ctx.dry_run else ''}{message}")


def is_link(path: Path) -> bool:
    return path.is_junction() or path.is_symlink()


def remove_path(ctx: Ctx, path: Path) -> None:
    """Remove a file, link or directory. Links are unlinked, never recursed into."""
    if not (path.exists() or is_link(path)):
        return
    say(ctx, f"remove {path}")
    if ctx.dry_run:
        return
    if is_link(path):
        try:
            path.unlink()
        except OSError:
            path.rmdir()
    elif path.is_dir():
        shutil.rmtree(path)
    else:
        path.unlink()


def make_junction(link: Path, target: Path) -> None:
    if os.name == "nt":
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link), str(target)],
            check=True,
            capture_output=True,
            text=True,
        )
    else:
        link.symlink_to(target, target_is_directory=True)


def install_dir(ctx: Ctx, src: Path, dest: Path, *, allow_junction: bool = True) -> None:
    """Install src directory at dest according to ctx.mode."""
    if dest.name not in {PLUGIN_NAME, SKILL_NAME}:
        raise ValueError(f"refusing to manage unexpected destination: {dest}")
    mode = ctx.mode if allow_junction else "copy"
    if mode == "junction":
        if dest.is_junction() and Path(os.path.realpath(dest)) == src.resolve():
            say(ctx, f"junction already in place: {dest}")
            return
        remove_path(ctx, dest)
        say(ctx, f"junction {dest} -> {src}")
        if not ctx.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            make_junction(dest, src)
        return
    remove_path(ctx, dest)
    say(ctx, f"copy {src} -> {dest}")
    if not ctx.dry_run:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dest, ignore=COPY_IGNORE)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def backup_file(ctx: Ctx, path: Path) -> None:
    backup = path.with_name(f"{path.name}.bak-{time.strftime('%Y%m%d-%H%M%S')}")
    say(ctx, f"backup {path} -> {backup}")
    if not ctx.dry_run:
        shutil.copy2(path, backup)


# ---------------------------------------------------------------- ruff


def ruff_dest(ctx: Ctx) -> Path:
    return ctx.appdata / "ruff" / "ruff.toml"


def install_ruff(ctx: Ctx) -> None:
    src = ctx.repo / "configs" / "ruff" / "ruff.toml"
    dest = ruff_dest(ctx)
    if dest.is_file() and read_text(dest) == read_text(src):
        say(ctx, f"ruff.toml already up to date: {dest}")
        return
    if dest.is_file():
        backup_file(ctx, dest)
    say(ctx, f"install {src} -> {dest}")
    if not ctx.dry_run:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)


def uninstall_ruff(ctx: Ctx) -> None:
    src = ctx.repo / "configs" / "ruff" / "ruff.toml"
    dest = ruff_dest(ctx)
    if dest.is_file() and read_text(dest) == read_text(src):
        remove_path(ctx, dest)
    elif dest.exists():
        say(ctx, f"leaving {dest} (differs from harness baseline)")


# ---------------------------------------------------------------- antigravity


def plugin_dest(ctx: Ctx) -> Path:
    return ctx.home / ".gemini" / "config" / "plugins" / PLUGIN_NAME


def install_antigravity(ctx: Ctx) -> None:
    dest = plugin_dest(ctx)
    if ctx.mode == "plugins-json":
        print(
            "plugins-json mode: no files written. Register the plugin directory by hand "
            "(never edit ~/.gemini/config/config.json automatically):\n"
            + json.dumps({"plugins": [{"name": PLUGIN_NAME, "path": str(ctx.repo)}]}, indent=2)
        )
        return
    install_dir(ctx, ctx.repo, dest)


def uninstall_antigravity(ctx: Ctx) -> None:
    remove_path(ctx, plugin_dest(ctx))


# ---------------------------------------------------------------- claude / codex / agents


def skill_src(ctx: Ctx) -> Path:
    return ctx.repo / "skills" / SKILL_NAME


def install_skill(ctx: Ctx, root: Path) -> None:
    install_dir(ctx, skill_src(ctx), root / "skills" / SKILL_NAME)


def uninstall_skill(ctx: Ctx, root: Path) -> None:
    remove_path(ctx, root / "skills" / SKILL_NAME)


def claude_hook_script(ctx: Ctx) -> Path:
    return ctx.home / ".claude" / "hooks" / PLUGIN_NAME / "ruff_post_edit.py"


def hook_command(ctx: Ctx) -> str:
    return f'python "{claude_hook_script(ctx).as_posix()}"'


def is_ours(entry: object) -> bool:
    if not isinstance(entry, dict):
        return False
    return any(
        isinstance(h, dict) and HOOK_MARKER in str(h.get("command", ""))
        for h in entry.get("hooks", [])
    )


def merge_hook(settings: dict, command: str) -> dict:
    """Return settings with exactly one rqn PostToolUse hook; other keys untouched."""
    hooks = settings.setdefault("hooks", {})
    post = [e for e in hooks.get("PostToolUse", []) if not is_ours(e)]
    post.append(
        {
            "matcher": "Write|Edit|MultiEdit|NotebookEdit",
            "hooks": [{"type": "command", "command": command, "timeout": 15}],
        }
    )
    hooks["PostToolUse"] = post
    return settings


def unmerge_hook(settings: dict) -> dict:
    hooks = settings.get("hooks")
    if isinstance(hooks, dict) and "PostToolUse" in hooks:
        post = [e for e in hooks["PostToolUse"] if not is_ours(e)]
        if post:
            hooks["PostToolUse"] = post
        else:
            del hooks["PostToolUse"]
        if not hooks:
            del settings["hooks"]
    return settings


def settings_path(ctx: Ctx) -> Path:
    return ctx.home / ".claude" / "settings.json"


def write_settings(ctx: Ctx, path: Path, before: str, settings: dict) -> None:
    after = json.dumps(settings, indent=2, ensure_ascii=False) + "\n"
    if after == before:
        say(ctx, f"settings unchanged: {path}")
        return
    if path.is_file():
        backup_file(ctx, path)
    say(ctx, f"write {path}")
    if not ctx.dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(after, encoding="utf-8")


def load_settings(path: Path) -> tuple[str, dict]:
    try:
        if not path.is_file():
            return "", {}
        text = read_text(path)
    except OSError as err:
        raise RuntimeError(f"cannot read settings file {path}: {err}") from err
    if not text.strip():
        return text, {}
    try:
        data = json.loads(text)
    except json.JSONDecodeError as err:
        raise RuntimeError(f"invalid JSON in settings file {path}: {err}") from err
    if not isinstance(data, dict):
        raise RuntimeError(f"settings file {path} must contain a JSON object")
    return text, data


def install_claude(ctx: Ctx) -> None:
    install_skill(ctx, ctx.home / ".claude")
    script = claude_hook_script(ctx)
    say(ctx, f"copy hook script -> {script}")
    if not ctx.dry_run:
        script.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ctx.repo / "hooks" / "ruff_post_edit.py", script)
    path = settings_path(ctx)
    before, settings = load_settings(path)
    write_settings(ctx, path, before, merge_hook(settings, hook_command(ctx)))


def uninstall_claude(ctx: Ctx) -> None:
    uninstall_skill(ctx, ctx.home / ".claude")
    remove_path(ctx, claude_hook_script(ctx).parent)
    path = settings_path(ctx)
    if path.is_file():
        before, settings = load_settings(path)
        write_settings(ctx, path, before, unmerge_hook(settings))


# ---------------------------------------------------------------- dispatch


def run(ctx: Ctx, targets: list[str], *, uninstall: bool) -> None:
    for target in targets:
        say(ctx, f"== {'uninstall' if uninstall else 'install'} {target}")
        match target:
            case "ruff":
                (uninstall_ruff if uninstall else install_ruff)(ctx)
            case "antigravity":
                (uninstall_antigravity if uninstall else install_antigravity)(ctx)
            case "claude":
                (uninstall_claude if uninstall else install_claude)(ctx)
            case "codex" | "agents":
                root = ctx.home / f".{target}"
                (uninstall_skill if uninstall else install_skill)(ctx, root)


def resolve_targets(values: list[str]) -> list[str]:
    if "all" in values:
        return list(DEFAULT_TARGETS)
    return list(dict.fromkeys(values))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--mode", choices=["copy", "junction", "plugins-json"], default="copy")
    parser.add_argument(
        "--target", nargs="+", choices=["all", *ALL_TARGETS], default=["all"], help="Targets"
    )
    parser.add_argument("--dry-run", action="store_true", help="Show actions only")
    parser.add_argument("--uninstall", action="store_true", help="Remove what was installed")
    parser.add_argument("--home", type=Path, default=Path.home(), help="Home directory override")
    parser.add_argument(
        "--appdata",
        type=Path,
        default=Path(os.environ.get("APPDATA") or Path.home() / ".config"),
        help="Roaming app data override (ruff config lives in <appdata>/ruff)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    ctx = Ctx(
        home=args.home.resolve(),
        appdata=args.appdata.resolve(),
        dry_run=args.dry_run,
        mode=args.mode,
    )
    try:
        run(ctx, resolve_targets(args.target), uninstall=args.uninstall)
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
