#!/usr/bin/env python3
"""List one person's commits in one or more repositories, grouped by ticket, as raw material for a status update.

    python git_activity.py                               # this repository, last 7 days, your git user
    python git_activity.py ../api ../web --since "2 weeks ago"
    python git_activity.py --author "Sam" --json

It only runs `git log` and `git config`; nothing is changed or sent. Standard library only, plus git.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

TICKET = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b|(?<![\w&])#\d+\b")


def git(repo: Path, *args) -> str:
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace")
    if done.returncode:
        raise RuntimeError((done.stderr.strip() or f"git {args[0]} failed").splitlines()[-1])
    return done.stdout


def parse(log: str) -> list:
    """Commits from `git log --numstat` with \\x1e before each commit and \\x1f between its fields."""
    out = []
    for block in log.split("\x1e")[1:]:
        head, _, rest = block.partition("\n")
        sha, day, subject = head.split("\x1f", 2)
        files = [line for line in rest.splitlines() if line.count("\t") >= 2]
        out.append({"sha": sha, "day": day, "subject": subject, "files": len(files)})
    return out


def commits(repo: Path, since: str, author: str = "") -> list:
    if not author:
        try:
            author = git(repo, "config", "user.email").strip()
        except RuntimeError:
            raise RuntimeError("no git user.email is set: pass --author") from None
    log = git(repo, "log", "--branches", "--no-merges", f"--since={since}", f"--author={author}", "--fixed-strings",
              "--date=short", "--numstat", "--format=%x1e%h%x1f%ad%x1f%s")
    return parse(log)


def by_ticket(rows: list) -> dict:
    groups = {}
    for row in rows:
        found = TICKET.search(row["subject"])
        groups.setdefault(found.group(0) if found else "no ticket", []).append(row)
    return groups


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("repos", nargs="*", type=Path, help="repositories (default: this folder)")
    ap.add_argument("--since", default="7 days ago", help='a date or "2 weeks ago" (default: 7 days ago)')
    ap.add_argument("--author", default="", help="name or email (default: git's user.email)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    result, failed = {}, False
    for repo in args.repos or [Path(".")]:
        try:
            result[repo.resolve().name] = by_ticket(commits(repo, args.since, args.author))
        except (RuntimeError, OSError) as e:
            print(f"{repo}: {e}", file=sys.stderr)
            failed = True
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for name, groups in result.items():
            print(f"{name}: {sum(map(len, groups.values()))} commit(s) since {args.since}")
            for ticket, rows in groups.items():
                print(f"  {ticket}")
                for r in rows:
                    print(f"    {r['day']}  {r['sha']}  {r['subject']}  ({r['files']} file(s))")
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
