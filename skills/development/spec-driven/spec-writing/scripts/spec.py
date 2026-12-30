#!/usr/bin/env python3
"""Create and check specs whose requirements can be traced to tasks and tests.

Usage:
    python spec.py new docs/specs/login/spec.md --title "Login" [--domain banking]
    python spec.py check docs/specs/login/spec.md
    python spec.py tasks docs/specs/login/tasks.md --spec docs/specs/login/spec.md
    python spec.py trace docs/specs/login/spec.md --tests tests [--code src] [--out trace.md]

new    writes a spec skeleton; it never overwrites a file.
check  finds missing sections, requirements without testable criteria, vague words, open questions.
tasks  checks that tasks cover every must requirement, have a "Done when", and prints what is ready to start.
trace  lists which tests and code mention each requirement ID; REQ-001 and REQ_001 both count.

Exit codes: 0 no errors, 1 errors found, 2 wrong usage. Warnings never fail unless --strict is given.
A trace proves that a test names a requirement, not that the test checks it well.

Standard library only (Python 3.8+). Only `new` and `--out` write files.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

SECTIONS = ["Problem", "Goals", "Non-goals", "Requirements", "Failure cases", "Constraints", "Open questions"]
REQ_HEAD = re.compile(r"^###\s+(REQ-\d{3,})\s*:\s*(.*)$")
CRITERION = re.compile(r"^\s*[-*]\s+(REQ-\d{3,}\.\d+)\s*:\s*(.+)$")
ANY_ID = re.compile(r"(?<![A-Za-z0-9])REQ[-_](\d{3,})(?:[._](\d+))?(?!\d)", re.I)
PRIORITY = re.compile(r"^\s*[-*]\s*Priority\s*:\s*(\w+)", re.I | re.M)
STATUS = re.compile(r"^Status\s*:\s*(\w+)", re.I | re.M)
PLACEHOLDER = re.compile(r"\bTODO\b|\bTBD\b|\?\?\?|<[a-z][a-z ]+>")
VAGUE = re.compile(r"\b(fast|quickly|slow|easy|easily|simple|user[- ]friendly|intuitive|robust|flexible|efficient(?:ly)?|"
                   r"appropriate(?:ly)?|reasonable|adequate|as needed|if possible|etc|and so on|several|some|many|"
                   r"seamless(?:ly)?|modern|secure(?:ly)?|scalable|reliable|reliably|properly|correctly)\b", re.I)
MEASURE = re.compile(r"\d")
TASK = re.compile(r"^\s*[-*]\s+\[([ xX])\]\s+(T\d+)\s*:\s*(.+)$")
FIELD = re.compile(r"^\s+[-*]\s*(Done when|Depends)\s*:\s*(.*)$", re.I)
TEXT_SUFFIXES = {".py", ".kt", ".kts", ".java", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".go", ".rs", ".c", ".h",
                 ".cc", ".cpp", ".hpp", ".cs", ".swift", ".dart", ".scala", ".php", ".rb", ".robot", ".resource",
                 ".feature", ".md", ".yaml", ".yml", ".json", ".xml", ".sh", ".ps1", ".sql", ".bp", ".aidl", ".te"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", "build", "dist", "out", "target", ".venv", "venv", ".gradle",
             ".idea", "vendor"}
MAX_FILE = 1_000_000

TEMPLATE = """# Spec: {title}

Status: draft
Domain: {domain}

## Problem

TODO: who has the problem, what happens today, and why it matters. No solution yet.

## Goals

- TODO: an outcome you could measure

## Non-goals

- TODO: something a reader might expect that this will not do

## Requirements

### REQ-001: TODO short name

WHEN TODO trigger, the system SHALL TODO one observable behaviour.

- Priority: must
- Source: TODO person, ticket, standard or regulation
- Acceptance:
  - REQ-001.1: Given TODO, when TODO, then TODO

## Failure cases

- IF TODO goes wrong, THEN the system SHALL TODO (add it as a requirement above if it needs a test)

## Constraints

- Performance: TODO a number and how it is measured, or "none"
- Security and privacy: TODO or "none"
- Compatibility: TODO or "none"
- Compliance: TODO or "none"

## Open questions

- [ ] TODO question, and who can answer it

## Decisions

| Date | Decision | Why | Alternatives rejected |
|---|---|---|---|
"""


def section_bodies(text: str) -> dict:
    """{section title in lower case: its text} for every '## ' heading."""
    out, name = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip().lower()
            out[name] = []
        elif name is not None:
            out[name].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def parse_requirements(text: str) -> list:
    """Requirements in order: id, title, line, statement, priority, criteria [(id, text)]."""
    found, current = [], None
    for number, line in enumerate(text.splitlines(), 1):
        head = REQ_HEAD.match(line)
        if head:
            current = {"id": head.group(1), "title": head.group(2).strip(), "line": number, "body": [], "criteria": []}
            found.append(current)
        elif line.startswith("## ") or line.startswith("### "):
            current = None
        elif current is not None:
            criterion = CRITERION.match(line)
            if criterion:
                current["criteria"].append((criterion.group(1), criterion.group(2).strip()))
            else:
                current["body"].append(line)
    for req in found:
        body = "\n".join(req.pop("body"))
        priority = PRIORITY.search(body)
        req["priority"] = priority.group(1).lower() if priority else ""
        req["statement"] = " ".join(line.strip() for line in body.splitlines()
                                    if line.strip() and not line.lstrip().startswith(("-", "*")))
    return found


def open_questions(text: str) -> list:
    body = section_bodies(text).get("open questions", "")
    return [m.group(1).strip() for m in re.finditer(r"^\s*[-*]\s+\[ \]\s+(.+)$", body, re.M)]


def check_spec(text: str) -> tuple:
    """(errors, warnings), each a list of messages."""
    errors, warnings = [], []
    sections = section_bodies(text)
    for name in SECTIONS:
        if name.lower() not in sections:
            errors.append(f"missing section '## {name}'")
        elif not sections[name.lower()] and name not in ("Open questions", "Requirements"):
            errors.append(f"section '## {name}' is empty; write 'none' if it does not apply")
    for number, line in enumerate(text.splitlines(), 1):
        if PLACEHOLDER.search(line):
            errors.append(f"line {number}: placeholder left: {line.strip()[:70]}")

    requirements = parse_requirements(text)
    if not requirements:
        errors.append("no requirements; each one starts with '### REQ-001: name'")
    seen = set()
    for req in requirements:
        rid = req["id"]
        if rid in seen:
            errors.append(f"{rid}: used twice; IDs are never reused")
        seen.add(rid)
        shall = len(re.findall(r"\bSHALL\b", req["statement"]))
        if shall == 0:
            errors.append(f"{rid}: no 'SHALL' statement, so it does not say what the system must do")
        elif shall > 1:
            warnings.append(f"{rid}: {shall} SHALLs; split it so each can pass or fail alone")
        if not req["criteria"]:
            errors.append(f"{rid}: no acceptance criterion ('- {rid}.1: Given ..., when ..., then ...')")
        for cid, _ in req["criteria"]:
            if not cid.startswith(rid + "."):
                errors.append(f"{rid}: criterion {cid} belongs to another requirement")
        ids = [cid for cid, _ in req["criteria"]]
        for cid in sorted({c for c in ids if ids.count(c) > 1}):
            errors.append(f"{rid}: criterion {cid} is used twice")
        if req["priority"] not in ("must", "should", "could"):
            errors.append(f"{rid}: priority must be must, should or could")
        for where, sentence in [(rid, req["statement"])] + req["criteria"]:
            vague = VAGUE.search(sentence)
            if vague and not MEASURE.search(sentence):
                warnings.append(f"{where}: '{vague.group(0)}' cannot be tested; give a number or an observable result")
    if requirements and not re.search(r"\bIF\b.+\bTHEN\b", text):
        warnings.append("no failure behaviour ('IF ... THEN the system SHALL ...'); most defects live there")

    questions = open_questions(text)
    status = STATUS.search(text)
    if not status or status.group(1).lower() not in ("draft", "approved", "superseded"):
        errors.append("'Status:' must be draft, approved or superseded")
    elif status.group(1).lower() == "approved" and questions:
        errors.append(f"approved with {len(questions)} open question(s); answer them or set the status to draft")
    elif questions:
        warnings.append(f"{len(questions)} open question(s) block approval")
    return errors, warnings


def parse_tasks(text: str) -> list:
    tasks, current = [], None
    for number, line in enumerate(text.splitlines(), 1):
        head = TASK.match(line)
        if head:
            current = {"id": head.group(2), "title": head.group(3).strip(), "line": number,
                       "done": head.group(1).lower() == "x", "done_when": "", "depends": [],
                       "reqs": sorted({f"REQ-{m.group(1)}" for m in ANY_ID.finditer(head.group(3))})}
            tasks.append(current)
            continue
        field = FIELD.match(line)
        if field and current:
            if field.group(1).lower() == "depends":
                current["depends"] = re.findall(r"T\d+", field.group(2))
            else:
                current["done_when"] = field.group(2).strip()
    return tasks


def check_tasks(tasks: list, requirements: list) -> tuple:
    errors, warnings = [], []
    if not tasks:
        return ["no tasks; each one starts with '- [ ] T1: title (REQ-001)'"], warnings
    ids = [t["id"] for t in tasks]
    known = {r["id"] for r in requirements}
    for tid in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f"{tid}: used twice")
    for task in tasks:
        if not task["done_when"]:
            errors.append(f"{task['id']}: no 'Done when:' line with a command or an observable result")
        if not task["reqs"]:
            warnings.append(f"{task['id']}: names no requirement; is it needed?")
        for rid in task["reqs"]:
            if rid not in known:
                errors.append(f"{task['id']}: {rid} is not in the spec")
        for dep in task["depends"]:
            if dep not in ids:
                errors.append(f"{task['id']}: depends on unknown task {dep}")
    covered = {rid for t in tasks for rid in t["reqs"]}
    for req in requirements:
        if req["id"] not in covered:
            (errors if req["priority"] == "must" else warnings).append(f"{req['id']}: no task implements it")
    cycle = find_cycle({t["id"]: t["depends"] for t in tasks})
    if cycle:
        errors.append("tasks depend on each other in a loop: " + " -> ".join(cycle))
    return errors, warnings


def find_cycle(graph: dict) -> list:
    state = {}

    def visit(node: str, path: list) -> list:
        state[node] = "open"
        for nxt in graph.get(node, []):
            if state.get(nxt) == "open":
                return path[path.index(nxt):] + [nxt] if nxt in path else [node, nxt]
            if nxt in graph and nxt not in state:
                found = visit(nxt, path + [nxt])
                if found:
                    return found
        state[node] = "closed"
        return []

    for start in graph:
        if start not in state:
            found = visit(start, [start])
            if found:
                return found
    return []


def ready(tasks: list) -> list:
    done = {t["id"] for t in tasks if t["done"]}
    return [t for t in tasks if not t["done"] and all(d in done for d in t["depends"])]


def text_files(paths: list):
    for base in paths:
        if base.is_file():
            yield base
            continue
        for folder, subdirs, files in os.walk(base):
            subdirs[:] = sorted(d for d in subdirs if d not in SKIP_DIRS)
            for name in sorted(files):
                if Path(name).suffix.lower() in TEXT_SUFFIXES:
                    yield Path(folder) / name


def mentions(paths: list, exclude: set = frozenset()) -> dict:
    """{'REQ-001' or 'REQ-001.2': ['file:line', ...]} for every ID named in the files."""
    found = {}
    for path in text_files(paths):
        if path.resolve() in exclude:
            continue
        try:
            if path.stat().st_size > MAX_FILE:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for m in ANY_ID.finditer(line):
                key = f"REQ-{m.group(1)}" + (f".{m.group(2)}" if m.group(2) else "")
                found.setdefault(key, []).append(f"{path.as_posix()}:{number}")
    return found


def trace(requirements: list, tests: dict, code: dict) -> dict:
    rows, known = [], set()
    for req in requirements:
        criteria = [cid for cid, _ in req["criteria"]]
        known.update([req["id"], *criteria])
        covered = [cid for cid in criteria if cid in tests]
        in_tests = sorted({w for key in [req["id"], *criteria] for w in tests.get(key, [])})
        in_code = sorted({w for key in [req["id"], *criteria] for w in code.get(key, [])})
        rows.append({"id": req["id"], "title": req["title"], "priority": req["priority"], "tests": in_tests,
                     "code": in_code, "criteria": len(criteria),
                     "criteria_missing": [c for c in criteria if c not in covered]})
    stale = {k: v for k, v in tests.items() if k not in known}
    return {"rows": rows, "stale": stale}


def trace_markdown(result: dict) -> str:
    lines = ["| Requirement | Priority | Tests | Criteria named by a test | Code |", "|---|---|---|---|---|"]
    for r in result["rows"]:
        named = r["criteria"] - len(r["criteria_missing"])
        lines.append(f"| {r['id']} {r['title'].replace('|', '/')} | {r['priority']} | "
                     f"{'<br>'.join(r['tests'][:5]) or '**none**'} | {named}/{r['criteria']} | "
                     f"{'<br>'.join(r['code'][:3]) or '-'} |")
    return "\n".join(lines) + "\n"


def report(errors: list, warnings: list, strict: bool, ok: str) -> int:
    for message in errors:
        print(f"ERROR {message}")
    for message in warnings:
        print(f"WARN  {message}")
    failed = bool(errors) or (strict and bool(warnings))
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)." + ("" if failed else f" {ok}"))
    return 1 if failed else 0


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        print(f"cannot read {path}: {exc.strerror or exc}", file=sys.stderr)
        sys.exit(2)


def cmd_new(args) -> int:
    if args.file.exists():
        print(f"{args.file} already exists; edit it instead", file=sys.stderr)
        return 2
    args.file.parent.mkdir(parents=True, exist_ok=True)
    args.file.write_text(TEMPLATE.format(title=args.title, domain=args.domain), encoding="utf-8")
    print(f"wrote {args.file}. Replace every TODO, then run: check {args.file}")
    return 0


def cmd_check(args) -> int:
    errors, warnings = check_spec(read(args.file))
    return report(errors, warnings, args.strict, "The form is right; a person still approves the content.")


def cmd_tasks(args) -> int:
    tasks = parse_tasks(read(args.file))
    errors, warnings = check_tasks(tasks, parse_requirements(read(args.spec)))
    code = report(errors, warnings, args.strict, "Every must requirement has a task.")
    if not errors:
        print(f"Done: {sum(t['done'] for t in tasks)} of {len(tasks)}.")
        for t in ready(tasks):
            print(f"Ready: {t['id']} {t['title']}  (done when: {t['done_when']})")
    return code


def cmd_trace(args) -> int:
    requirements = parse_requirements(read(args.file))
    for path in args.tests + args.code:
        if not path.exists():
            print(f"no such path: {path}", file=sys.stderr)
            return 2
    skip = {args.file.resolve()} | ({args.out.resolve()} if args.out else set())
    result = trace(requirements, mentions(args.tests, skip), mentions(args.code, skip))
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(trace_markdown(result))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(trace_markdown(result), encoding="utf-8")
    errors = [f"{r['id']}: no test names it" for r in result["rows"] if not r["tests"] and r["priority"] == "must"]
    warnings = [f"{r['id']}: no test names it" for r in result["rows"] if not r["tests"] and r["priority"] != "must"]
    warnings += [f"{r['id']}: no test names {', '.join(r['criteria_missing'])}" for r in result["rows"]
                 if r["tests"] and r["criteria_missing"]]
    warnings += [f"{key} is named in {where[0]} but is not in the spec" for key, where in sorted(result["stale"].items())]
    if not requirements:
        errors.append("the spec has no requirements")
    if args.json:
        return 1 if errors or (args.strict and warnings) else 0
    return report(errors, warnings, args.strict, "Every must requirement is named by a test.")


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command")
    p = sub.add_parser("new", help="write a spec skeleton")
    p.add_argument("file", type=Path)
    p.add_argument("--title", required=True)
    p.add_argument("--domain", default="general")
    p = sub.add_parser("check", help="check a spec")
    p.add_argument("file", type=Path)
    p.add_argument("--strict", action="store_true", help="warnings fail too")
    p = sub.add_parser("tasks", help="check a task list against its spec")
    p.add_argument("file", type=Path)
    p.add_argument("--spec", type=Path, required=True)
    p.add_argument("--strict", action="store_true")
    p = sub.add_parser("trace", help="map requirements to tests and code")
    p.add_argument("file", type=Path)
    p.add_argument("--tests", type=Path, action="append", required=True, help="test file or folder (repeatable)")
    p.add_argument("--code", type=Path, action="append", default=[], help="source file or folder (repeatable)")
    p.add_argument("--out", type=Path, help="also write the table to this file")
    p.add_argument("--json", action="store_true")
    p.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)
    if not args.command:
        ap.print_help()
        return 2
    return {"new": cmd_new, "check": cmd_check, "tasks": cmd_tasks, "trace": cmd_trace}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
