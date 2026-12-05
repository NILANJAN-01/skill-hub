#!/usr/bin/env python3
"""Find pytest tests that never run, cannot fail, or are fragile.

    python pytest_audit.py .                    # a project or a folder of tests
    python pytest_audit.py tests/test_cart.py --json
    python pytest_audit.py tests --fail-on error     # for CI; also: warn

error  shadowed-test (same name twice: only the last runs), tuple-assert (always true),
       uncollected-class (Test class with __init__ is not collected)
warn   no-assert, returns-value, sleep, broad-raises, swallowed-error, missing-reason, environ-write

Files are parsed, never imported or run. Standard library only.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "env", "build", "dist", "__pycache__", "fixtures", "site-packages"}
TEST_FILE = re.compile(r"^(test_.*|.*_test|conftest)\.py$")
CHECKER = re.compile(r"^_?(assert|check|verify|expect|validate)|^(raises|warns|fail|deprecated_call|fnmatch_lines|re_match_lines)$")


def dotted(node) -> str:
    if isinstance(node, ast.Call):
        node = node.func
    if isinstance(node, ast.Attribute):
        return dotted(node.value) + "." + node.attr
    return node.id if isinstance(node, ast.Name) else ""


def own_nodes(func):
    """Every node of a function, without the bodies of functions or classes defined inside it."""
    stack = list(func.body)
    while stack:
        node = stack.pop()
        yield node
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            stack.extend(ast.iter_child_nodes(node))


def checks_something(func) -> bool:
    for node in ast.walk(func):
        if isinstance(node, (ast.Assert, ast.Raise)):
            return True
        if isinstance(node, ast.Call) and CHECKER.search(dotted(node).rsplit(".", 1)[-1]):
            return True
    return False


def audit_source(name: str, source: str) -> list[dict]:
    found = []

    def add(rule, level, node, message, test=""):
        found.append({"file": name, "line": node.lineno, "rule": rule, "level": level, "test": test,
                      "message": message})

    def marks(node, test):
        for dec in node.decorator_list:
            label = dotted(dec)
            if label.endswith(("mark.skip", "mark.xfail")):
                keywords = {k.arg for k in dec.keywords} if isinstance(dec, ast.Call) else set()
                positional = bool(isinstance(dec, ast.Call) and dec.args and label.endswith("skip"))
                if "reason" not in keywords and not positional:
                    add("missing-reason", "warn", dec, "%s without reason=" % label.rsplit(".", 1)[-1], test)

    def test_function(func, test):
        marks(func, test)
        if not checks_something(func):
            add("no-assert", "warn", func, "nothing is asserted: it passes unless something raises", test)
        for node in own_nodes(func):
            if isinstance(node, ast.Assert) and isinstance(node.test, ast.Tuple) and node.test.elts:
                add("tuple-assert", "error", node, "assert on a tuple is always true: remove the parentheses", test)
            elif isinstance(node, ast.Return) and node.value is not None \
                    and not (isinstance(node.value, ast.Constant) and node.value.value is None):
                add("returns-value", "warn", node, "a test's return value is ignored: assert it", test)
            elif isinstance(node, ast.Call):
                label = dotted(node)
                if label == "time.sleep":
                    add("sleep", "warn", node, "fixed sleep: wait for a condition or fake the clock", test)
                if label.endswith("raises") and node.args and dotted(node.args[0]) in ("Exception", "BaseException") \
                        and not any(k.arg == "match" for k in node.keywords):
                    add("broad-raises", "warn", node, "raises(Exception) also passes on unrelated bugs", test)
            elif isinstance(node, ast.ExceptHandler) and all(isinstance(s, ast.Pass) for s in node.body):
                add("swallowed-error", "warn", node, "exception silently ignored in a test", test)
            elif isinstance(node, (ast.Assign, ast.AugAssign, ast.Delete)):
                targets = node.targets if isinstance(node, (ast.Assign, ast.Delete)) else [node.target]
                if any(isinstance(t, ast.Subscript) and dotted(t.value) == "os.environ" for t in targets):
                    add("environ-write", "warn", node, "leaks into other tests: use monkeypatch.setenv", test)

    def scope(body, prefix, collected):
        seen = {}
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
                test = prefix + node.name
                redefinable = {dotted(d).rsplit(".", 1)[-1] for d in node.decorator_list} & {"overload", "setter"}
                if node.name in seen and not redefinable:
                    add("shadowed-test", "error", node,
                        "replaces the test of the same name on line %d, which never runs" % seen[node.name], test)
                seen[node.name] = node.lineno
                if collected:
                    test_function(node, test)
            elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
                marks(node, prefix + node.name)
                init = any(isinstance(n, ast.FunctionDef) and n.name == "__init__" for n in node.body)
                has_tests = any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")
                                for n in node.body)
                unittest_style = any("TestCase" in dotted(b) for b in node.bases)
                if init and has_tests and not unittest_style:
                    add("uncollected-class", "error", node, "pytest skips a Test class that defines __init__",
                        prefix + node.name)
                scope(node.body, prefix + node.name + "::", not init or unittest_style)

    if Path(name).name != "conftest.py":
        scope(ast.parse(source).body, "", True)
    return sorted(found, key=lambda f: f["line"])


def files_in(target: Path):
    if target.is_file():
        yield target
        return
    for path in sorted(target.rglob("*.py")):
        if TEST_FILE.match(path.name) and not SKIP_DIRS & set(path.relative_to(target).parts[:-1]):
            yield path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Find pytest tests that never run, cannot fail, or are fragile.")
    ap.add_argument("path")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", choices=("error", "warn"))
    opts = ap.parse_args(argv)
    target = Path(opts.path)
    files = list(files_in(target)) if target.exists() else []
    if not files:
        print("error: no test files found in %s" % target, file=sys.stderr)
        return 2
    findings, unread = [], []
    for path in files:
        try:
            findings += audit_source(path.as_posix(), path.read_text(encoding="utf-8-sig"))
        except (SyntaxError, UnicodeDecodeError, ValueError) as exc:
            unread.append("%s: %s" % (path.as_posix(), exc))
    count = {level: sum(1 for f in findings if f["level"] == level) for level in ("error", "warn")}
    if opts.json:
        print(json.dumps({"files": len(files), "counts": count, "findings": findings, "unread": unread}, indent=2))
    else:
        for f in findings:
            print("%-5s %s:%d [%s] %s: %s" % (f["level"].upper(), f["file"], f["line"], f["rule"], f["test"],
                                             f["message"]))
        for u in unread:
            print("not read: " + u)
        print("%d file(s): %d error(s), %d warning(s)" % (len(files), count["error"], count["warn"]))
    bad = count["error"] + (count["warn"] if opts.fail_on == "warn" else 0)
    return 1 if opts.fail_on and bad else 0


if __name__ == "__main__":
    sys.exit(main())
