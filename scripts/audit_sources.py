"""
Read-only audit of the external "Code Best Practices" source repositories.

Scans a source tree (never writes to it), flags known-problematic content and writes a
Markdown inventory. Exits 1 when zero files were scanned.

"""

from __future__ import annotations

import argparse
import logging
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

log = logging.getLogger("audit_sources")

DEFAULT_SOURCE = Path(r"C:\Repos\clones-forks\Code Best Practices")
DEFAULT_OUTPUT = Path(__file__).resolve().parent.parent / "docs" / "audit-inventory.md"
PRUNE_DIRS = frozenset({".git", "target", "node_modules"})
PYTHON_HINT = re.compile(
    r"python|pytest|ruff|uv\b|pandas|polars|duckdb|pyspark|fastapi|pydantic|django|flask|"
    r"scrap|etl|data-",
    re.IGNORECASE,
)
TRUNCATED_SKILL = ("agents", "plugins", "data-engineering", "skills", "data-quality-frameworks")
FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---", re.DOTALL)


@dataclass
class Report:
    """
    Aggregated metrics and findings produced by scanning a source tree.

    Attributes:
        scanned: Total number of files visited.
        by_top: File count grouped by top-level directory name.
        by_ext: File count grouped by lowercase file extension.
        hooks: Relative POSIX paths of discovered ``hooks.json`` files.
        truncated: Relative POSIX paths flagged as truncated content.
        skills: Tuples of ``(path, description)`` for all ``SKILL.md`` files.
        python_skills: Subset of ``skills`` matching Python/data keywords.

    """

    scanned: int = 0
    by_top: Counter = field(default_factory=Counter)
    by_ext: Counter = field(default_factory=Counter)
    hooks: list[str] = field(default_factory=list)
    truncated: list[str] = field(default_factory=list)
    skills: list[tuple[str, str]] = field(default_factory=list)
    python_skills: list[tuple[str, str]] = field(default_factory=list)


def iter_files(root: Path):
    """
    Yield files under root, pruning excluded directories (read-only walk).

    Args:
        root: Root directory to traverse without following junctions.

    Yields:
        Path: Discovered regular file paths under ``root``.

    """

    stack = [root]
    while stack:
        current = stack.pop()
        try:
            entries = list(current.iterdir())
        except OSError as exc:
            log.warning("cannot read %s: %s", current, exc)
            continue
        for entry in entries:
            if entry.is_dir():
                if entry.name not in PRUNE_DIRS and not entry.is_junction():
                    stack.append(entry)
            elif entry.is_file():
                yield entry


def skill_description(path: Path) -> str:
    """
    Extract the frontmatter description from a ``SKILL.md`` file.

    Args:
        path: Path to the ``SKILL.md`` file.

    Returns:
        str: Truncated description text, or an empty string if missing or unreadable.

    """

    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    match = FRONTMATTER.match(text)
    if match:
        for line in match.group(1).splitlines():
            if line.startswith("description:"):
                return line.split(":", 1)[1].strip().strip("\"'")[:140]
    return ""


def scan(root: Path) -> Report:
    """
    Scan the source tree and collect inventory metrics and flags.

    Args:
        root: Resolved root directory to audit in read-only mode.

    Returns:
        Report: Aggregated counts, flagged files, and candidate Python skills.

    """

    report = Report()
    for path in iter_files(root):
        rel = path.relative_to(root)
        parts = rel.parts
        report.scanned += 1
        report.by_top[parts[0] if len(parts) > 1 else "(root)"] += 1
        report.by_ext[path.suffix.lower() or "(none)"] += 1
        rel_posix = rel.as_posix()
        if path.name == "hooks.json":
            report.hooks.append(rel_posix)
        if parts[: len(TRUNCATED_SKILL)] == TRUNCATED_SKILL and path.name in {
            "SKILL.md",
            "details.md",
        }:
            report.truncated.append(rel_posix)
        if path.name == "SKILL.md":
            desc = skill_description(path)
            report.skills.append((rel_posix, desc))
            if PYTHON_HINT.search(rel_posix) or PYTHON_HINT.search(desc):
                report.python_skills.append((rel_posix, desc))
    return report


def render(root: Path, report: Report) -> str:
    """
    Render the audit report as a Markdown document.

    Args:
        root: Source root directory recorded in the report header.
        report: Collected audit metrics and findings.

    Returns:
        str: Formatted Markdown inventory text.

    """

    out = [
        "# Audit inventory",
        "",
        f"Source (read-only, external): `{root}`",
        f"Files scanned: **{report.scanned}** (excluded dirs: {', '.join(sorted(PRUNE_DIRS))})",
        f"SKILL.md files: **{len(report.skills)}**; python/data-related candidates: "
        f"**{len(report.python_skills)}**",
        "",
        "## Files per top-level directory",
        "",
        "| Directory | Files |",
        "|---|---|",
        *(f"| `{k}` | {v} |" for k, v in sorted(report.by_top.items())),
        "",
        "## Top file extensions",
        "",
        "| Extension | Files |",
        "|---|---|",
        *(f"| `{k}` | {v} |" for k, v in report.by_ext.most_common(15)),
        "",
        "## Flagged: hooks.json (NOT imported: shell scripts / `prompt` hooks)",
        "",
        *(f"- `{h}`" for h in sorted(report.hooks)),
        "",
        "## Flagged: truncated content (NOT imported)",
        "",
        *(f"- `{t}`" for t in sorted(report.truncated)),
        "",
        "## Python / data related skill candidates",
        "",
        "| Path | Description |",
        "|---|---|",
        *(f"| `{p}` | {d.replace('|', '/')} |" for p, d in sorted(report.python_skills)),
        "",
    ]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    """
    Parse CLI arguments, execute the read-only audit, and output the inventory.

    Args:
        argv: Optional list of CLI arguments. Defaults to ``sys.argv[1:]``.

    Returns:
        int: Process exit code (0 on success, 1 when source is missing or empty).

    """
    
    parser = argparse.ArgumentParser(
        description=__doc__.strip().splitlines()[0],
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE, help="Source repos root")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Markdown output")
    parser.add_argument("--dry-run", action="store_true", help="Print instead of writing output")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    root = args.source.resolve()
    if not root.is_dir():
        log.error("source not found: %s", root)
        return 1
    report = scan(root)
    if report.scanned == 0:
        log.error("zero files scanned under %s", root)
        return 1
    text = render(root, report)
    if args.dry_run:
        print(text)
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8", newline="\n")
        log.info("wrote %s (%d files scanned)", args.output, report.scanned)
    return 0


if __name__ == "__main__":
    sys.exit(main())
