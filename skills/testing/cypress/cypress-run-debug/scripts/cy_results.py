#!/usr/bin/env python3
"""Explain Cypress failures from JUnit XML reports (reporter "junit").

    python cy_results.py results/                 # a folder of reports, or single files
    python cy_results.py results/*.xml --json

Prints each failure with its likely kind, the spec and line, what to check, and the command to rerun
the failed specs. Exit code: 0 all passed, 1 failures, 2 no readable report. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# (kind, pattern on the failure message, what to check); the first match wins
KINDS = [
    ("removed-api", r"was removed in Cypress", "Replace the removed API; the message names the replacement."),
    ("request-never-happened", r"No request ever occurred",
     "The intercept did not match, or the action never sent it. Check method and URL, and register cy.intercept first."),
    ("response-too-slow", r"No response ever occurred",
     "The request was sent but not answered in time. Check the server before raising the timeout."),
    ("app-error", r"originated from your application code|uncaught:exception",
     "The application threw. Fix the application; do not silence uncaught:exception."),
    ("visit-failed", r"cy\.visit\(\)`? failed", "Is the app running, and is baseUrl right? Check the status code."),
    ("detached-element", r"detached from the DOM|page updated while|disappeared from the page",
     "The page re-rendered mid-chain. Assert the new state, then query again."),
    ("not-actionable", r"failed because (this|the) element|is being covered|is not visible|is disabled",
     "A user could not do this either. Wait for the overlay or enabled state; avoid force: true."),
    ("element-not-found", r"Expected to find (element|content)",
     "Check the selector, whether the page or data loaded, and open the screenshot."),
    ("assertion", r"expected .* (to|not)\b|AssertionError", "Compare expected and actual: is the code or the test wrong?"),
    ("task-failed", r"cy\.task\(", "Check the task registered in setupNodeEvents and its logs."),
    ("timeout", r"Timed out", "Find what was still pending; raise a timeout only with a reason."),
]
LOCATION = re.compile(r"webpack://[^/]*/+(?:\./)?([^\s:()]+\.[jt]sx?):(\d+):\d+")


def classify(message: str, kind_attr: str) -> tuple[str, str]:
    text = "%s %s" % (kind_attr, message)
    for kind, pattern, advice in KINDS:
        if re.search(pattern, text, re.I):
            return kind, advice
    return "other", "Read the message and the stack."


def read_report(path: Path) -> dict:
    root = ET.parse(path).getroot()
    spec = next((s.get("file") for s in root.iter("testsuite") if s.get("file")), "") or ""
    spec = spec.replace("\\", "/")
    cases = []
    for case in root.iter("testcase"):
        problem = case.find("failure")
        if problem is None:
            problem = case.find("error")
        status = "skipped" if case.find("skipped") is not None else "failed" if problem is not None else "passed"
        entry = {"test": case.get("name", "?"), "spec": spec, "status": status}
        if problem is not None:
            message = " ".join((problem.get("message") or "").split())
            body = problem.text or ""
            entry["kind"], entry["advice"] = classify(message, problem.get("type", ""))
            entry["message"] = re.sub(r"\s*https://on\.cypress\.io/\S+", "", message)[:300]
            found = LOCATION.search(body)
            entry["at"] = "%s:%s" % (found.group(1), found.group(2)) if found else spec
        cases.append(entry)
    return {"spec": spec, "cases": cases}


def collect(targets: list[Path]) -> tuple[list[dict], list[str]]:
    reports, errors = [], []
    for target in targets:
        files = sorted(target.rglob("*.xml")) if target.is_dir() else [target]
        for path in files:
            try:
                report = read_report(path)
            except (ET.ParseError, OSError) as exc:
                errors.append("%s: %s" % (path, exc))
                continue
            reports.append(report)
    return reports, errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Explain Cypress failures from JUnit XML.")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    opts = ap.parse_args(argv)
    reports, errors = collect([Path(p) for p in opts.paths])
    cases = [c for r in reports for c in r["cases"]]
    if not cases:
        print("error: no test results read\n  " + "\n  ".join(errors or ["no XML reports with test cases found"]),
              file=sys.stderr)
        return 2
    failed = [c for c in cases if c["status"] == "failed"]
    specs = sorted({c["spec"] for c in failed if c["spec"]})
    rerun = 'npx cypress run --spec "%s"' % ",".join(specs) if specs else ""
    totals = {s: sum(1 for c in cases if c["status"] == s) for s in ("passed", "failed", "skipped")}
    if opts.json:
        print(json.dumps({"totals": totals, "failures": failed, "rerun": rerun, "unread": errors}, indent=2))
    else:
        print("%d test(s): %d passed, %d failed, %d skipped" % (len(cases), totals["passed"], totals["failed"],
                                                               totals["skipped"]))
        for kind in sorted({c["kind"] for c in failed}):
            group = [c for c in failed if c["kind"] == kind]
            print("\n%s (%d): %s" % (kind, len(group), group[0]["advice"]))
            for c in group:
                print("  - %s\n      at %s\n      %s" % (c["test"], c["at"], c["message"]))
        if rerun:
            print("\nrerun: " + rerun)
        for e in errors:
            print("not read: " + e)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
