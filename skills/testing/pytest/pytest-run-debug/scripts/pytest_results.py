#!/usr/bin/env python3
"""Explain pytest failures from JUnit XML (pytest --junitxml=report.xml).

    python pytest_results.py report.xml
    python pytest_results.py run1.xml run2.xml run3.xml     # tests that both passed and failed are flaky
    python pytest_results.py reports/ --json

Groups failures by kind (collection, missing fixture, setup, assertion, exception ...) and prints the
command that reruns them. Node ids are exact with `-o junit_family=xunit1`; otherwise the file path is
worked out from the class name. Exit code: 0 all passed, 1 failures, 2 no readable report.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ADVICE = {
    "collection": "The file could not be imported or collected, so none of its tests ran. Fix this first.",
    "missing-fixture": "Define the fixture, fix its name, or install the plugin that provides it.",
    "setup-error": "A fixture failed before the test ran. Fix the fixture or what it connects to.",
    "teardown-error": "Cleanup failed after the test. It can break later tests.",
    "strict-xpass": "A test marked xfail passed. Remove the mark, or check the test still reaches the bug.",
    "timeout": "Find what blocks; do not only raise the limit.",
    "assertion": "Compare the values: is the code or the expectation wrong?",
    "exception": "The code raised. Start at the last frame inside the project.",
}
ORDER = list(ADVICE)


def classify(tag: str, message: str, body: str) -> tuple[str, str]:
    """(kind, one-line cause) of a <failure> or <error> element."""
    lines = [line.strip() for line in message.splitlines() if line.strip()]
    first = lines[0] if lines else ""
    text = message + "\n" + body
    if "collection failure" in message:
        cause = re.findall(r"^E\s+(\S.*)$", body, re.M)
        return "collection", cause[-1] if cause else first
    missing = re.search(r"fixture '([^']+)' not found", text)
    if missing:
        return "missing-fixture", "fixture '%s' not found" % missing.group(1)
    for stage in ("setup", "teardown"):
        found = re.match(r'failed on %s with "(.*)' % stage, first)
        if found:
            return stage + "-error", found.group(1).rstrip('"')
    if first.startswith("[XPASS(strict)]"):
        return "strict-xpass", first
    if re.search(r"Timeout \(>|\bTimeoutExpired\b|\bTimeoutError\b", first):
        return "timeout", first
    if first.startswith(("assert", "AssertionError", "Failed: DID NOT")):
        return "assertion", first
    return ("exception" if tag == "failure" else "setup-error"), first


def node_id(case) -> str:
    name, classname, path = case.get("name", "?"), case.get("classname", ""), case.get("file", "")
    if not classname:  # a collection failure: the name is the module
        return path.replace("\\", "/") if path else name.replace(".", "/") + ".py"
    parts = classname.split(".")
    classes = []
    while len(parts) > 1 and parts[-1][:1].isupper():
        classes.insert(0, parts.pop())
    path = path.replace("\\", "/") if path else "/".join(parts) + ".py"
    return "::".join([path] + classes + [name])


def read_report(path: Path) -> list[dict]:
    cases = []
    for case in ET.parse(path).getroot().iter("testcase"):
        entry = {"id": node_id(case), "status": "passed"}
        for tag in ("failure", "error"):
            problem = case.find(tag)
            if problem is not None:
                kind, cause = classify(tag, problem.get("message") or "", problem.text or "")
                where = re.findall(r"^([\w./\\-]+\.py):(\d+): ", problem.text or "", re.M)
                entry.update(status="failed", kind=kind, cause=cause[:300],
                             at="%s:%s" % (where[-1][0].replace("\\", "/"), where[-1][1]) if where else "")
                break
        if case.find("skipped") is not None:
            entry["status"] = "skipped"
        cases.append(entry)
    return cases


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Explain pytest failures from JUnit XML.")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    opts = ap.parse_args(argv)
    cases, unread = [], []
    for target in (Path(p) for p in opts.paths):
        for path in sorted(target.rglob("*.xml")) if target.is_dir() else [target]:
            try:
                cases += read_report(path)
            except (ET.ParseError, OSError) as exc:
                unread.append("%s: %s" % (path, exc))
    if not cases:
        print("error: no test results read\n  " + "\n  ".join(unread or ["no test cases found"]), file=sys.stderr)
        return 2
    statuses, failures = {}, {}
    for c in cases:
        statuses.setdefault(c["id"], set()).add(c["status"])
        if c["status"] == "failed":
            failures[c["id"]] = c
    flaky = sorted(i for i, s in statuses.items() if {"passed", "failed"} <= s)
    found = sorted(failures.values(), key=lambda c: (ORDER.index(c["kind"]), c["id"]))
    rerun = "python -m pytest " + " ".join('"%s"' % c["id"] for c in found[:20]) if found else ""
    totals = {"tests": len(statuses), "failed": len(found),
              "skipped": sum(1 for s in statuses.values() if s == {"skipped"})}
    if opts.json:
        print(json.dumps({"totals": totals, "failures": found, "flaky": flaky, "rerun": rerun, "unread": unread},
                         indent=2))
    else:
        print("%(tests)d test(s): %(failed)d failed, %(skipped)d skipped" % totals)
        for kind in ORDER:
            group = [c for c in found if c["kind"] == kind]
            if group:
                print("\n%s (%d): %s" % (kind, len(group), ADVICE[kind]))
                for c in group:
                    print("  - %s%s\n      %s" % (c["id"], "  (%s)" % c["at"] if c["at"] else "", c["cause"]))
        if flaky:
            print("\nflaky (passed and failed):\n  " + "\n  ".join(flaky))
        if rerun:
            print("\nrerun%s: %s" % (" (first 20)" if len(found) > 20 else "", rerun))
        for u in unread:
            print("not read: " + u)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
