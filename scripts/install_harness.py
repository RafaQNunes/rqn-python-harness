"""
Install, update or uninstall the rqn-python-harness on this machine.

Targets
  ruff         %APPDATA%/ruff/ruff.toml (backup when different)
  antigravity  ~/.gemini/config/plugins/rqn-python-harness (copy/junction/print snippet)
  claude       ~/.claude/skills/python-personal-standards + PostToolUse hook merged into
               ~/.claude/settings.json (idempotent, other keys preserved)
  codex        ~/.codex/skills/python-personal-standards      (opt-in, not part of "all")
  agents       ~/.agents/skills/python-personal-standards     (opt-in, not part of "all")
  copilot      ~/.copilot/skills/python-personal-standards    (opt-in, not part of "all")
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
ALL_TARGETS = (*DEFAULT_TARGETS, "codex", "agents", "copilot")


@dataclass(frozen=True)
class Ctx:
    """
    Execution context passed across installer operations.

    Attributes:
        home: User home directory override.
        appdata: Roaming application data directory override.
        dry_run: When True, print planned actions without modifying files.
        mode: Installation mode (``copy``, ``junction``, or ``plugins-json``).
        repo: Source repository root path.

    """

    home: Path
    appdata: Path
    dry_run: bool = False
    mode: str = "copy"
    repo: Path = REPO_ROOT


def say(ctx: Ctx, message: str) -> None:
    """
    Print a status message, prefixed when running in dry-run mode.

    Args:
        ctx: Installer execution context.
        message: Status text to display.

    """

    print(f"{'[dry-run] ' if ctx.dry_run else ''}{message}")


def is_link(path: Path) -> bool:
    """
    Return whether the path is a directory junction or symbolic link.

    Args:
        path: Filesystem path to inspect.

    Returns:
        bool: True if ``path`` is a junction or symlink, otherwise False.

    """

    return path.is_junction() or path.is_symlink()


def remove_path(ctx: Ctx, path: Path) -> None:
    """
    Remove a file, link, or directory safely.

    Links and junctions are unlinked without recursing into their targets.

    Args:
        ctx: Installer execution context.
        path: Target path to remove.

    """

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
    """
    Create a Windows directory junction (or POSIX symlink) pointing to target.

    Args:
        link: Destination link path to create.
        target: Existing target directory path.

    """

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
    """
    Install a source directory at destination according to ``ctx.mode``.

    Args:
        ctx: Installer execution context.
        src: Source directory path.
        dest: Destination path whose name must match the plugin or skill name.
        allow_junction: Whether junction mode is permitted for this target.

    Raises:
        ValueError: If ``dest.name`` is not an expected managed directory name.

    """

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
    """
    Read a UTF-8 text file.

    Args:
        path: File path to read.

    Returns:
        str: File contents decoded as UTF-8.

    """

    return path.read_text(encoding="utf-8")


def backup_file(ctx: Ctx, path: Path) -> None:
    """
    Create a timestamped backup copy next to an existing file.

    Args:
        ctx: Installer execution context.
        path: Existing file to back up.

    """

    backup = path.with_name(f"{path.name}.bak-{time.strftime('%Y%m%d-%H%M%S')}")
    say(ctx, f"backup {path} -> {backup}")
    if not ctx.dry_run:
        shutil.copy2(path, backup)


# ---------------------------------------------------------------- ruff


def ruff_dest(ctx: Ctx) -> Path:
    """
    Return the destination path for the user-level Ruff configuration.

    Args:
        ctx: Installer execution context.

    Returns:
        Path: Target ``ruff.toml`` path under ``ctx.appdata``.

    """

    return ctx.appdata / "ruff" / "ruff.toml"


def install_ruff(ctx: Ctx) -> None:
    """
    Install the baseline ``ruff.toml`` configuration with backup on diff.

    Args:
        ctx: Installer execution context.

    """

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
    """
    Remove the installed ``ruff.toml`` only when it matches the harness baseline.

    Args:
        ctx: Installer execution context.

    """

    src = ctx.repo / "configs" / "ruff" / "ruff.toml"
    dest = ruff_dest(ctx)
    if dest.is_file() and read_text(dest) == read_text(src):
        remove_path(ctx, dest)
    elif dest.exists():
        say(ctx, f"leaving {dest} (differs from harness baseline)")


# ---------------------------------------------------------------- antigravity


def plugin_dest(ctx: Ctx) -> Path:
    """
    Return the destination directory for the Antigravity plugin.

    Args:
        ctx: Installer execution context.

    Returns:
        Path: Target plugin directory under ``ctx.home``.

    """

    return ctx.home / ".gemini" / "config" / "plugins" / PLUGIN_NAME


def install_antigravity(ctx: Ctx) -> None:
    """
    Install the harness as an Antigravity plugin or print manual config JSON.

    Args:
        ctx: Installer execution context.

    """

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
    """
    Remove the installed Antigravity plugin directory or junction.

    Args:
        ctx: Installer execution context.

    """

    remove_path(ctx, plugin_dest(ctx))


# ---------------------------------------------------------------- claude / codex / agents


def skill_src(ctx: Ctx) -> Path:
    """
    Return the source directory of the ``python-personal-standards`` skill.

    Args:
        ctx: Installer execution context.

    Returns:
        Path: Skill source directory inside the repository.

    """

    return ctx.repo / "skills" / SKILL_NAME


def install_skill(ctx: Ctx, root: Path) -> None:
    """
    Install the personal standards skill under the given agent root directory.

    Args:
        ctx: Installer execution context.
        root: Agent configuration root directory (e.g., ``~/.claude``).

    """

    install_dir(ctx, skill_src(ctx), root / "skills" / SKILL_NAME)


def uninstall_skill(ctx: Ctx, root: Path) -> None:
    """
    Remove the personal standards skill from the given agent root directory.

    Args:
        ctx: Installer execution context.
        root: Agent configuration root directory.

    """

    remove_path(ctx, root / "skills" / SKILL_NAME)


def claude_hook_script(ctx: Ctx) -> Path:
    """
    Return the destination path for Claude's copy of ``ruff_post_edit.py``.

    Args:
        ctx: Installer execution context.

    Returns:
        Path: Target hook script path under ``~/.claude/hooks``.

    """

    return ctx.home / ".claude" / "hooks" / PLUGIN_NAME / "ruff_post_edit.py"


def hook_command(ctx: Ctx) -> str:
    """
    Build the shell command string invoking Claude's PostToolUse hook.

    Args:
        ctx: Installer execution context.

    Returns:
        str: Command string using POSIX separators for portability.

    """

    return f'python "{claude_hook_script(ctx).as_posix()}"'


def is_ours(entry: object) -> bool:
    """
    Return whether a hook entry belongs to this harness.

    Args:
        entry: Candidate hook entry from ``settings.json``.

    Returns:
        bool: True when any hook command contains ``HOOK_MARKER``.

    """

    if not isinstance(entry, dict):
        return False
    return any(
        isinstance(h, dict) and HOOK_MARKER in str(h.get("command", ""))
        for h in entry.get("hooks", [])
    )


def merge_hook(settings: dict, command: str) -> dict:
    """
    Return settings with exactly one rqn PostToolUse hook; other keys untouched.

    Args:
        settings: Parsed Claude ``settings.json`` dictionary.
        command: Hook command string to register.

    Returns:
        dict: Updated settings dictionary.

    """
    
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
    """
    Remove the harness PostToolUse hook entry from settings if present.

    Args:
        settings: Parsed Claude ``settings.json`` dictionary.

    Returns:
        dict: Updated settings dictionary with empty hook containers pruned.

    """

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
    """
    Return the path to Claude's ``settings.json`` file.

    Args:
        ctx: Installer execution context.

    Returns:
        Path: Target ``settings.json`` path under ``ctx.home``.

    """

    return ctx.home / ".claude" / "settings.json"


def write_settings(ctx: Ctx, path: Path, before: str, settings: dict) -> None:
    """
    Write updated settings JSON to disk, creating a backup when changed.

    Args:
        ctx: Installer execution context.
        path: Destination ``settings.json`` path.
        before: Previous file contents used to detect changes.
        settings: Updated settings dictionary to serialize.

    """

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
    """
    Load and validate a JSON settings file.

    Args:
        path: Path to the settings file to read.

    Returns:
        tuple[str, dict]: Raw file contents and parsed JSON object dictionary.

    Raises:
        RuntimeError: If the file cannot be read, is invalid JSON, or is not an object.

    """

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
    """
    Install the skill, PostToolUse hook script, and Claude settings entry.

    Args:
        ctx: Installer execution context.

    """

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
    """
    Remove the Claude skill, hook script directory, and settings hook entry.

    Args:
        ctx: Installer execution context.

    """

    uninstall_skill(ctx, ctx.home / ".claude")
    remove_path(ctx, claude_hook_script(ctx).parent)
    path = settings_path(ctx)
    if path.is_file():
        before, settings = load_settings(path)
        write_settings(ctx, path, before, unmerge_hook(settings))


# ---------------------------------------------------------------- dispatch


def run(ctx: Ctx, targets: list[str], *, uninstall: bool) -> None:
    """
    Execute install or uninstall handlers for each requested target.

    Args:
        ctx: Installer execution context.
        targets: Ordered list of target names to process.
        uninstall: When True, remove targets instead of installing them.

    """

    for target in targets:
        say(ctx, f"== {'uninstall' if uninstall else 'install'} {target}")
        match target:
            case "ruff":
                (uninstall_ruff if uninstall else install_ruff)(ctx)
            case "antigravity":
                (uninstall_antigravity if uninstall else install_antigravity)(ctx)
            case "claude":
                (uninstall_claude if uninstall else install_claude)(ctx)
            case "codex" | "agents" | "copilot":
                root = ctx.home / f".{target}"
                (uninstall_skill if uninstall else install_skill)(ctx, root)


def resolve_targets(values: list[str]) -> list[str]:
    """
    Expand ``all`` to default targets and deduplicate preserving order.

    Args:
        values: Raw target names parsed from the CLI.

    Returns:
        list[str]: Ordered, deduplicated target names.

    """

    if "all" in values:
        return list(DEFAULT_TARGETS)
    return list(dict.fromkeys(values))


def build_parser() -> argparse.ArgumentParser:
    """
    Build and configure the installer command-line argument parser.

    Returns:
        argparse.ArgumentParser: Configured parser with default help values.

    """

    parser = argparse.ArgumentParser(
        description=__doc__.strip().splitlines()[0],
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
    """
    Parse CLI arguments and run the installer or uninstaller.

    Args:
        argv: Optional list of CLI arguments. Defaults to ``sys.argv[1:]``.

    Returns:
        int: Process exit code (0 on success, 1 on handled runtime errors).

    """
    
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
