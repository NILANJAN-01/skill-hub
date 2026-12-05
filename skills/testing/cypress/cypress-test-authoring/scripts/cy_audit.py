#!/usr/bin/env python3
"""Audit Cypress specs and config for flaky patterns, risky habits and APIs removed in Cypress 16.

    python cy_audit.py .                      # a project or a folder of specs
    python cy_audit.py cypress/e2e --json
    python cy_audit.py . --fail-on error      # for CI; also: warn

It reads JavaScript and TypeScript by pattern; nothing is run. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CODE = {".js", ".ts", ".jsx", ".tsx", ".mjs", ".cjs"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", "coverage", "downloads", "screenshots", "videos"}
CONFIG = re.compile(r"^cypress\.config\.(js|ts|mjs|cjs)$")
SPEC = re.compile(r"\.(cy|spec|test)\.[jt]sx?$")
TOKENS = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|`(?:\\.|[^`\\])*`|//[^\n]*|/\*(?:.|\n)*?\*/')

# (rule, level, pattern, advice)
LINE_RULES = [
    ("removed-env", "error", r"\bCypress\.env\s*\(",
     "Cypress.env() was removed in 16: use cy.env([...]) for secrets, Cypress.expose() for public values"),
    ("removed-exec", "error", r"\bcy\.exec\s*\(", "cy.exec() was removed in 16: register a task and call cy.task()"),
    ("removed-end", "error", r"\bcy\.end\s*\(|^\s*\.end\(\)\s*;?\s*$", "cy.end() was removed in 16: delete the call"),
    ("fixed-wait", "warn", r"\bcy\.wait\(\s*\d", "fixed wait: wait on an intercept alias or assert on the page"),
    ("focused-test", "error", r"\b(it|describe|context|specify)\.only\s*\(", ".only hides every other test"),
    ("skipped-test", "info", r"\b(it|describe|context|specify)\.skip\s*\(", "skipped test: say why and when it returns"),
    ("brittle-selector", "warn",
     r"\b(?:cy\.get|\.find)\(\s*(['\"`])(?:\.[\w-]|[^'\"`]*(?::nth-|\s>\s))|\bcy\.xpath\(",
     "selector tied to styling or layout: use a data-cy attribute or cy.getByRole()"),
    ("absolute-url", "warn", r"\bcy\.visit\(\s*['\"`]https?://", "set baseUrl and visit a path"),
    ("forced-action", "warn", r"\bforce\s*:\s*true\b", "force: true skips the checks a user would hit"),
    ("assigned-command", "warn", r"\b(?:const|let|var)\s+\w+\s*=\s*cy\.(?:get|find|contains|visit|request)\b",
     "commands do not return values: use .then() or an alias"),
    ("async-test", "warn", r"\b(?:it|beforeEach|before)\(\s*(?:['\"`].*?['\"`]\s*,\s*)?async\b",
     "do not mix async functions with Cypress commands"),
    ("literal-password", "warn", r"(?i)pass(word)?.*\.type\(\s*(['\"`])(?!\{)[^'\"`$]{3,}\2",
     "password in the spec: read it with cy.env() and type it with { log: false }"),
]
REMOVED_CONFIG = {
    "experimentalMemoryManagement": "use manageBrowserMemory",
    "experimentalSourceRewriting": "removed; for subresource integrity use removeSRIAttributes",
    "experimentalFastVisibility": "use visibilityStrategy",
    "execTimeout": "removed with cy.exec(); use taskTimeout",
    "allowCypressEnv": "removed with Cypress.env()",
}
TEST_START = re.compile(r"\b(?:it|specify)(?:\.only)?\s*\(")
ASSERTS = re.compile(r"\.should\(|\.and\(|\bexpect\(|\bassert\b|\.contains\(|\bcy\.wait\(\s*['\"`]@|\bcy\.(?:assert|check|verify)\w*\(")


def mask(source: str, strings: bool) -> str:
    """Blank comments (and, when strings is True, string contents) while keeping every offset."""
    def blank(match):
        text = match.group(0)
        if text.startswith("/"):
            return re.sub(r"[^\n]", " ", text)
        return text[0] + re.sub(r"[^\n]", " ", text[1:-1]) + text[-1] if strings else text
    return TOKENS.sub(blank, source)


def closing(masked: str, open_at: int) -> int:
    depth = 0
    for i in range(open_at, len(masked)):
        if masked[i] == "(":
            depth += 1
        elif masked[i] == ")":
            depth -= 1
            if depth == 0:
                return i
    return len(masked)


def audit_source(name: str, source: str, is_config: bool = False) -> list[dict]:
    found = []

    def add(rule, level, line, message, code):
        found.append({"file": name, "line": line, "rule": rule, "level": level, "message": message,
                      "code": code.strip()[:120]})

    kept, bare = mask(source, False), mask(source, True)
    original = source.split("\n")
    for number, line in enumerate(kept.split("\n"), 1):
        if is_config:
            for key, advice in REMOVED_CONFIG.items():
                if re.search(r"\b%s\s*:" % key, line):
                    add("removed-config", "error", number, "%s: %s (Cypress 16)" % (key, advice), original[number - 1])
        for rule, level, pattern, advice in LINE_RULES:
            if re.search(pattern, line):
                add(rule, level, number, advice, original[number - 1])
    if SPEC.search(name):
        for match in TEST_START.finditer(bare):
            end = closing(bare, match.end() - 1)
            body = kept[match.end():end]
            if ("=>" in body or "function" in body) and not ASSERTS.search(body):
                number = bare.count("\n", 0, match.start()) + 1
                add("no-assertion", "warn", number, "test asserts nothing: add .should() or expect()",
                    original[number - 1])
    return sorted(found, key=lambda f: f["line"])


def files_in(target: Path):
    if target.is_file():
        yield target
        return
    for path in sorted(target.rglob("*")):
        parts = path.relative_to(target).parts
        if not path.is_file() or path.suffix not in CODE or SKIP_DIRS & set(parts[:-1]):
            continue
        inside = "cypress" in (target.resolve().name,) + parts[:-1]  # folders of this project, not of the machine
        if CONFIG.match(path.name) or ".cy." in path.name or inside and not path.name.endswith(".d.ts"):
            yield path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audit Cypress specs and config.")
    ap.add_argument("path")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", choices=("error", "warn"))
    opts = ap.parse_args(argv)
    target = Path(opts.path)
    files = list(files_in(target)) if target.exists() else []
    if not files:
        print("error: no Cypress specs or config found in %s" % target, file=sys.stderr)
        return 2
    findings = []
    for path in files:
        findings += audit_source(path.as_posix(), path.read_text(encoding="utf-8-sig", errors="replace"),
                                 bool(CONFIG.match(path.name)))
    count = {level: sum(1 for f in findings if f["level"] == level) for level in ("error", "warn", "info")}
    if opts.json:
        print(json.dumps({"files": len(files), "counts": count, "findings": findings}, indent=2))
    else:
        for f in findings:
            print("%-5s %s:%d [%s] %s\n      %s" % (f["level"].upper(), f["file"], f["line"], f["rule"],
                                                   f["message"], f["code"]))
        print("%d file(s): %d error(s), %d warning(s), %d info" % (len(files), count["error"], count["warn"],
                                                                  count["info"]))
    bad = count["error"] + (count["warn"] if opts.fail_on == "warn" else 0)
    return 1 if opts.fail_on and bad else 0


if __name__ == "__main__":
    sys.exit(main())
