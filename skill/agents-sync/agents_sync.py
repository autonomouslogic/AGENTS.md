#!/usr/bin/env python3
"""Sync the shared AGENTS.md section into local git checkouts.

Usage, from a checkout of this repo:

    python3 skill/agents-sync/agents_sync.py [--dry-run] [--json] [--source PATH] \
        [--source-url URL --source-date ISO8601] REPO [REPO ...]

Each REPO must be a git checkout. The script replaces the text between the
shared markers in the repo's AGENTS.md with the text of the shared file. It
creates AGENTS.md when the repo has none. Text outside the markers belongs to
the repo and stays as it is.

Options:

    --dry-run   report the changes and write nothing
    --json      print the report as JSON
    --source    shared AGENTS.md to sync (default: AGENTS.base.md next to
                this script's repo). Pass it when the script runs from a copy.
    --source-url, --source-date
                name the repo the shared file comes from, and the time of its
                latest commit. The marker shows both. Pass them together.

The script never commits. The agents-sync skill reviews the result and makes
the commit. The script uses only the standard library, so it works with any
git host.

A synced repo looks like this:

    <!-- BEGIN shared AGENTS.md (synced from https://github.com/autonomouslogic/AGENTS.md, latest commit 2026-12-17T09:58:59Z, edit the source instead) -->
    ## Pull requests
    ...
    <!-- END shared AGENTS.md -->

    ## Project-specific
    - Test: `make test`

The report lists "overlaps": the "## " headings that the repo's own content
also defines. The skill reads those sections to look for contradictions.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from typing import NamedTuple

ROOT = pathlib.Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = ROOT / "AGENTS.base.md"
BEGIN_PREFIX = "<!-- BEGIN shared AGENTS.md"
END = "<!-- END shared AGENTS.md -->"
BLOCK_RE = re.compile(re.escape(BEGIN_PREFIX) + r"[^\n]*-->\n.*?\n?" + re.escape(END), re.S)
PROJECT_STUB = (
    "## Project-specific\n\n"
    "<!-- Add this repo's commands and conventions here. -->"
)


class Origin(NamedTuple):
    url: str
    commit_date: str


def begin_marker(origin: Origin | None) -> str:
    if origin is None:
        return f"{BEGIN_PREFIX} (synced, edit the source instead) -->"
    return (f"{BEGIN_PREFIX} (synced from {origin.url}, "
            f"latest commit {origin.commit_date}, edit the source instead) -->")


def headings(text: str) -> set[str]:
    return {line[3:].strip() for line in text.splitlines() if line.startswith("## ")}


def render(existing: str | None, block: str) -> tuple[str, str, str]:
    """Return (new file text, status, repo content outside the block)."""
    if existing is None:
        return f"{block}\n\n{PROJECT_STUB}\n", "created", PROJECT_STUB
    if BLOCK_RE.search(existing):
        new = BLOCK_RE.sub(lambda m: block, existing, count=1)
        project = BLOCK_RE.sub("", existing, count=1)
        return new, ("unchanged" if new == existing else "updated"), project
    project = existing.strip()
    return f"{block}\n\n{project}\n", "updated", project


def sync_target(target: pathlib.Path, source_text: str, dry_run: bool,
                origin: Origin | None) -> dict:
    if not (target / ".git").exists():
        raise ValueError("not a git checkout (no .git found)")

    block = f"{begin_marker(origin)}\n{source_text.strip()}\n{END}"
    agents = target / "AGENTS.md"
    existing = agents.read_text() if agents.exists() else None
    new, status, project = render(existing, block)

    if status != "unchanged" and not dry_run:
        agents.write_text(new)

    return {
        "target": str(target),
        "agents_md": status,
        "overlaps": sorted(headings(project) & headings(source_text)),
    }


def format_report(report: dict) -> str:
    if "error" in report:
        return f"{report['target']}\n  ERROR: {report['error']}"
    lines = [report["target"], f"  AGENTS.md: {report['agents_md']}"]
    if report["overlaps"]:
        lines.append("  overlapping headings (check for contradictions): "
                     + ", ".join(report["overlaps"]))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Sync the shared AGENTS.md section into local git checkouts. Never commits."
    )
    parser.add_argument("targets", nargs="+", type=pathlib.Path,
                        help="git checkouts to update")
    parser.add_argument("--source", type=pathlib.Path, default=DEFAULT_SOURCE,
                        help="shared AGENTS.md (default: %(default)s)")
    parser.add_argument("--dry-run", action="store_true",
                        help="report what would change; write nothing")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    parser.add_argument("--source-url", help="repo the shared file comes from, for the marker")
    parser.add_argument("--source-date",
                        help="commit time of that repo's latest commit, ISO 8601")
    args = parser.parse_args(argv)
    if (args.source_url is None) != (args.source_date is None):
        parser.error("--source-url and --source-date must be given together")
    origin = Origin(args.source_url, args.source_date) if args.source_url else None

    source_text = args.source.read_text()
    reports, failed = [], False
    for target in args.targets:
        target = target.resolve()
        try:
            reports.append(sync_target(target, source_text, args.dry_run, origin))
        except (OSError, ValueError) as exc:
            failed = True
            reports.append({"target": str(target), "error": str(exc)})

    if args.json:
        print(json.dumps(reports, indent=2))
    else:
        print("\n".join(format_report(r) for r in reports))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
