#!/usr/bin/env python3
"""Audit GitHub Actions workflows for injection, wide permissions, unpinned actions and missing timeouts.

    python gha_audit.py .                     # a repository: reads .github/workflows
    python gha_audit.py .github/workflows/ci.yml --json
    python gha_audit.py . --fail-on error     # for CI; also: warn

It reads the YAML by indentation; nothing is run and nothing is sent anywhere. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

LEVELS = ["info", "warn", "error"]
UNTRUSTED = re.compile(
    r"\$\{\{[^}]*\b(?:github\.head_ref|github\.event\.(?:[\w.\[\]*]+\.)?"
    r"(?:title|body|message|head_ref|label\.name|page_name|default_branch|email|name|head\.ref|head\.label))\b[^}]*\}\}")
SECRET = re.compile(r"\$\{\{\s*secrets\.[\w-]+\s*\}\}")
USES = re.compile(r"^\s*(?:-\s+)?uses:\s*['\"]?([^\s'\"#]+)")
KEY = re.compile(r"^(\s*)(?:-\s+)?([\w-]+):(.*)$")


def indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def strip_comment(line: str) -> str:
    return re.sub(r"(^|\s)#.*$", r"\1", line)


def script_lines(lines: list) -> list:
    """[(line number, text)] of every `run:` and `script:` value, including block text."""
    out, i = [], 0
    while i < len(lines):
        m = KEY.match(lines[i])
        if m and m.group(2) in ("run", "script"):
            base = lines[i].index(m.group(2) + ":")
            out.append((i + 1, m.group(3)))
            i += 1
            while i < len(lines) and (not lines[i].strip() or indent(lines[i]) > base):
                out.append((i + 1, lines[i]))
                i += 1
            continue
        i += 1
    return out


def jobs(lines: list) -> list:
    """[(name, line number, the job's lines)] under the top-level `jobs:` key."""
    start = next((i for i, l in enumerate(lines) if re.match(r"^jobs:\s*$", l)), None)
    if start is None:
        return []
    found, level = [], None
    for i in range(start + 1, len(lines)):
        line = lines[i]
        if not line.strip():
            continue
        if indent(line) == 0:
            break
        level = indent(line) if level is None else level
        m = re.match(r"^\s*([\w-]+):\s*$", line)
        if indent(line) == level and m:
            found.append((m.group(1), i + 1, []))
        elif found:
            found[-1][2].append(line)
    return found


def audit_source(text: str) -> list:
    raw = text.splitlines()
    lines = [strip_comment(l) for l in raw]
    out = []

    def add(rule, level, line, advice):
        out.append({"rule": rule, "level": level, "line": line, "advice": advice})

    for n, line in script_lines(lines):
        if UNTRUSTED.search(line):
            add("script-injection", "error", n, "text from outside becomes code: pass it through env: and use \"$NAME\"")
        if SECRET.search(line):
            add("secret-in-script", "warn", n, "pass the secret through env: instead of writing it into the command")
    for n, line in enumerate(lines, 1):
        m = USES.match(line)
        if m and not m.group(1).startswith(("./", "docker://")):
            action, _, ref = m.group(1).partition("@")
            if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", ref):
                ours = action.split("/")[0] in ("actions", "github")
                add("unpinned-action", "info" if ours else "warn", n,
                    f"{action} is not pinned to a full commit SHA; a tag or branch can be moved to other code")
        if re.match(r"^\s*permissions:\s*write-all\b", line):
            add("write-all", "error", n, "grants every permission: list only the ones the job needs")
    if not any(re.match(r"^\s*permissions:", l) for l in lines):
        add("no-permissions", "warn", 1, "no permissions: block, so the token gets the repository default; "
            "start with contents: read")
    trigger = re.search(r"\b(pull_request_target|workflow_run)\b", "\n".join(lines))
    if trigger:
        for n, line in enumerate(lines, 1):
            if re.search(r"^\s*(?:ref|repository):.*(?:head|merge_commit|refs/pull)", line):
                add("untrusted-checkout", "error", n,
                    f"checks out pull request code in a {trigger.group(1)} run, which has secrets and a write token")
    for name, n, body in jobs(lines):
        level = min((indent(l) for l in body if l.strip()), default=0)
        keys = {m.group(2) for m in map(KEY.match, body) if m and len(m.group(1)) == level}
        if "uses" not in keys and "timeout-minutes" not in keys:
            add("no-timeout", "info", n, f"job {name} has no timeout-minutes; a hung job runs for up to 6 hours")
    return sorted(out, key=lambda f: f["line"])


def workflow_files(target: Path) -> list:
    if target.is_file():
        return [target]
    folder = target / ".github" / "workflows"
    folder = folder if folder.is_dir() else target
    return sorted(p for p in folder.iterdir() if p.suffix in (".yml", ".yaml"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", type=Path, help="a repository, a workflow folder or one file")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", choices=["warn", "error"], help="exit 1 when something this serious is found")
    args = ap.parse_args(argv)
    if not args.path.exists():
        print(f"not found: {args.path}", file=sys.stderr)
        return 2
    files, found = workflow_files(args.path), []
    if not files:
        print(f"no workflow files in {args.path}", file=sys.stderr)
        return 2
    for p in files:
        found += [dict(f, file=p.as_posix()) for f in audit_source(p.read_text(encoding="utf-8", errors="replace"))]
    if args.json:
        print(json.dumps({"files": len(files), "findings": found}, indent=2))
    else:
        for f in found:
            print(f"{f['level']:<5} {f['file']}:{f['line']}  {f['rule']}: {f['advice']}")
        print(f"{len(files)} file(s), {len(found)} finding(s)")
    return int(bool(args.fail_on) and any(LEVELS.index(f["level"]) >= LEVELS.index(args.fail_on) for f in found))


if __name__ == "__main__":
    sys.exit(main())
