#!/usr/bin/env python3
"""Find public classes and functions that have no documentation, or documentation that no longer matches.

    python doc_audit.py src/                      # report
    python doc_audit.py src/ --fail-under 80      # exit 1 below 80% documented (for CI)
    python doc_audit.py app.py Cart.kt --json

Reports:
  missing        a public module, class, function or method without a doc comment
  name-only      the doc only repeats the name
  stale-param    the doc describes a parameter that does not exist
  missing-param  the doc has a parameter list, but leaves a parameter out

Python is read with its own parser. Kotlin, Java, TypeScript and JavaScript are read by pattern, so
unusual layouts can be missed. Tests, build output and dependencies are skipped when a folder is scanned.
It only reads files. Standard library only.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

PYTHON = {".py"}
BRACE = {".kt": "kotlin", ".java": "java", ".ts": "ts", ".tsx": "ts", ".js": "js", ".jsx": "js", ".mjs": "js"}
SKIP_DIRS = {".git", "node_modules", "build", "dist", "out", "target", "venv", ".venv", "__pycache__", "vendor",
             "third_party", ".gradle", ".idea", "coverage", "test", "tests", "androidTest", "__tests__", "fixtures"}
TEST_FILE = re.compile(r"^test_.*\.py$|_test\.py$|(Test|Tests|IT)\.(java|kt)$|\.(test|spec)\.[tj]sx?$|\.d\.ts$")
MAX_BYTES = 2_000_000


def words(text: str) -> list[str]:
    """Split an identifier or sentence into lower-case words, plural s removed."""
    parts = re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+", text)
    return [p.lower().rstrip("s") for p in parts]


def repeats_name(summary: str, name: str) -> bool:
    """True when the doc adds no word beyond the name (and filler such as 'the')."""
    filler = {"a", "an", "the", "thi", "function", "method", "class", "of", "to", "for", ""}
    said = set(words(summary)) - filler
    return bool(said) and said <= set(words(name))


class Report:
    """Running totals and findings of one audit."""
    def __init__(self):
        self.items, self.documented, self.findings, self.unread = 0, 0, [], []

    def check(self, path, line, kind, name, doc, params, listed):
        """doc: comment text or None. params: real parameter names. listed: names the doc describes."""
        self.items += 1

        def add(rule, detail=""):
            self.findings.append({"path": path, "line": line, "rule": rule, "kind": kind, "name": name,
                                  "detail": detail})

        if doc is None or not doc.strip():
            add("missing")
            return
        self.documented += 1
        if repeats_name(doc, name.split(".")[-1]):
            add("name-only", doc.strip().splitlines()[0][:80])
        if listed and params is not None:
            for extra in [p for p in listed if p not in params]:
                add("stale-param", extra)
            for absent in [p for p in params if p not in listed]:
                add("missing-param", absent)


# ---------------------------------------------------------------- Python
def google_params(doc: str) -> list[str]:
    """Parameter names a Python docstring describes (Google, reST and NumPy styles)."""
    names = re.findall(r"^\s*:param(?:\s+[\w\[\], .]+?)?\s+\*{0,2}(\w+)\s*:", doc, re.M)
    lines = doc.splitlines()
    for i, line in enumerate(lines):
        numpy = line.strip() == "Parameters" and i + 1 < len(lines) and set(lines[i + 1].strip()) == {"-"}
        if line.strip() not in ("Args:", "Arguments:") and not numpy:
            continue
        indent = None
        for entry in lines[i + (2 if numpy else 1):]:
            if not entry.strip():
                continue
            depth = len(entry) - len(entry.lstrip())
            if indent is None:
                indent = depth
            if depth < indent or (not numpy and depth <= len(line) - len(line.lstrip())):
                break
            if depth == indent:
                found = re.match(r"\s*\*{0,2}(\w+)\s*(\([^)]*\))?\s*:", entry)
                if found:
                    names.append(found.group(1))
                elif numpy:
                    break
    return names


def audit_python(path: str, source: str, report: Report) -> None:
    """Add the public module, classes, functions and methods of one Python file to the report."""
    tree = ast.parse(source)
    if tree.body:
        report.check(path, 1, "module", Path(path).stem, ast.get_docstring(tree), None, [])

    def visit(node, prefix):
        for child in node.body:
            if not isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if child.name.startswith("_"):
                continue
            decorators = {getattr(d, "id", getattr(d, "attr", "")) for d in child.decorator_list}
            if decorators & {"overload", "setter", "deleter", "override"}:
                continue
            name = prefix + child.name
            doc = ast.get_docstring(child)
            if isinstance(child, ast.ClassDef):
                report.check(path, child.lineno, "class", name, doc, None, [])
                visit(child, name + ".")
                continue
            a = child.args
            real = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
            real += [x.arg for x in (a.vararg, a.kwarg) if x]
            if prefix and real[:1] in (["self"], ["cls"]):
                real = real[1:]
            report.check(path, child.lineno, "method" if prefix else "function", name, doc, real,
                         google_params(doc or ""))

    visit(tree, "")


# ---------------------------------------------------------------- Kotlin, Java, TypeScript, JavaScript
TOKEN = re.compile(r'"""(?:.|\n)*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|`(?:\\.|[^`\\])*`'
                   r'|//[^\n]*|/\*(?:.|\n)*?\*/')


def mask(source: str) -> tuple[str, list[tuple[int, int, str]]]:
    """Blank out strings and comments, keeping offsets; return the doc comments as (start, end, text)."""
    docs = []

    def blank(match):
        text = match.group(0)
        if text.startswith("/**") and len(text) > 4:
            docs.append((match.start(), match.end(), text))
        return re.sub(r"[^\n]", " ", text)

    return TOKEN.sub(blank, source), docs


MODIFIERS = r"(?:(?:public|private|protected|internal|static|final|abstract|open|sealed|data|inner|value|enum|annotation" \
            r"|suspend|inline|operator|infix|override|default|synchronized|native|async|readonly|export|declare" \
            r"|companion|tailrec|external|const|lateinit|non-sealed)\s+)*"
DECLARATIONS = {
    "kotlin": [("type", r"^(?P<mods>" + MODIFIERS + r")(?:class|interface|object|fun\s+interface)\s+(?P<name>\w+)"),
               ("function", r"^(?P<mods>" + MODIFIERS + r")fun\s+(?:<[^>]*>\s*)?(?:[\w.<>?]+\.)?(?P<name>\w+)\s*\(")],
    "java": [("type", r"^(?P<mods>" + MODIFIERS + r")(?:class|interface|record|@interface|enum)\s+(?P<name>\w+)"),
             ("function", r"^(?P<mods>" + MODIFIERS + r")(?:<[^>]*>\s*)?(?:[\w.$]+(?:<[^;(){}=]*>)?(?:\[\])*\s+)?"
                          r"(?P<name>\w+)\s*\(")],
    "ts": [("type", r"^(?P<mods>" + MODIFIERS + r")(?:class|interface|type|enum)\s+(?P<name>\w+)"),
           ("function", r"^(?P<mods>" + MODIFIERS + r")function\s*\*?\s*(?P<name>\w+)\s*(?:<[^(]*>)?\("),
           ("function", r"^(?P<mods>" + MODIFIERS + r")(?:const|let)\s+(?P<name>\w+)\s*(?::[^=]+)?=\s*(?:async\s*)?"
                        r"(?:<[^(]*>)?(?=\([^()]*(?:\([^()]*\)[^()]*)*\)\s*(?::[^={]+)?=>)\("),
           ("method", r"^(?P<mods>" + MODIFIERS + r")(?:(?:get|set)\s+)?(?P<name>\w+)\s*(?:<[^(]*>)?\(")],
}
DECLARATIONS["js"] = DECLARATIONS["ts"]
KEYWORDS = {"if", "for", "while", "switch", "catch", "return", "new", "super", "this", "else", "do", "try", "when",
            "constructor", "function", "synchronized", "throw"}
OVERRIDES = re.compile(r"@Override\b(?:\s*@[\w.]+(?:\([^()]*\))?)*\s*$")
TYPE_HEAD = re.compile(r"\b(class|interface|object|enum|record|namespace)\b")


def parameters(masked: str, open_paren: int, language: str) -> list[str] | None:
    """Parameter names of the list that starts at open_paren, or None when they cannot be read."""
    depth, angle, parts, current = 0, 0, [], ""
    for i in range(open_paren, len(masked)):
        c = masked[i]
        if c in "([{":
            depth += 1
            if depth == 1:
                continue
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                break
        elif c == "<":
            angle += 1
        elif c == ">" and masked[i - 1] not in "-=":
            angle -= 1
        elif c == "," and depth == 1 and angle <= 0:
            parts.append(current)
            current = ""
            continue
        current += c
    else:
        return None
    parts.append(current)
    names = []
    for part in parts:
        part = re.sub(r"@\w+(\([^)]*\))?", " ", part).strip()
        if not part:
            continue
        if language == "java":
            found = re.search(r"(\w+)\s*(\[\])*$", part)
        else:
            if part[0] in "{[":
                return None
            found = re.match(r"(?:(?:public|private|protected|readonly|vararg|noinline|crossinline|val|var)\s+)*"
                             r"(?:\.\.\.)?(\w+)", part)
        if not found:
            return None
        if found.group(1) != "this":
            names.append(found.group(1))
    return names


def is_public(language: str, mods: str, inside: list[str], kind: str) -> bool:
    """Whether a declaration is part of the public surface; inside lists the open blocks, outermost first."""
    found = set(mods.split())
    if found & {"private", "internal", "protected", "override"}:
        return False
    if language == "java":
        return "public" in found or (bool(inside) and inside[-1] == "interface")
    if language in ("ts", "js"):
        if kind == "method":
            return bool(inside) and inside[0] == "exported"
        return "export" in found
    return True  # Kotlin is public unless it says otherwise


def audit_braces(path: str, source: str, language: str, report: Report) -> None:
    """Add the public declarations of one Kotlin, Java, TypeScript or JavaScript file to the report."""
    masked, docs = mask(source)
    stack: list[str] = []  # one entry per open brace: "exported", "interface", "type", "hidden" or "code"
    pending = None         # what the next opening brace belongs to
    offset = 0
    parens = 0
    for number, line in enumerate(masked.split("\n"), 1):
        stripped = line.strip()
        start = offset + len(line) - len(line.lstrip())
        # Declarations count only at top level or directly inside types, never inside a function body.
        if stripped and parens == 0 and all(b != "code" for b in stack):
            text = re.sub(r"^(@[\w.]+(\([^)]*\))?\s*)+", "", stripped)
            start += len(stripped) - len(text)
            companion = re.match(r"^(?P<mods>(?:\w+\s+)*)companion\s+object\b\s*(?=[:{]|$)", text)
            if language == "kotlin" and companion:  # unnamed: nothing to document, but its members count
                pending = "hidden" if "private" in companion.group("mods").split() else "type"
            for kind, pattern in DECLARATIONS[language]:
                if kind == "method" and not stack:
                    continue
                found = re.match(pattern, text)
                if not found or found.group("name") in KEYWORDS or text.startswith(("new ", "return ")):
                    continue
                if language == "java" and OVERRIDES.search(masked[max(0, start - 500):start]):
                    continue  # an override inherits the documentation of what it overrides
                name, mods = found.group("name"), found.group("mods") or ""
                public = is_public(language, mods, stack, kind) and "hidden" not in stack
                if TYPE_HEAD.search(text[:found.end()]) and kind == "type":
                    if not public:
                        pending = "hidden"
                    elif "interface" in text[:found.end()]:
                        pending = "interface"
                    else:
                        pending = "exported" if "export" in mods.split() or "exported" in stack else "type"
                is_constructor = language == "java" and kind == "function" and \
                    re.match(r"^" + MODIFIERS + re.escape(name) + r"\s*\(", text) is not None
                if public and not is_constructor and not name.startswith("_"):
                    doc, listed = None, []
                    before = [d for d in docs if d[1] <= start]
                    if before:
                        gap = re.sub(r"@[\w.]+(\([^()]*\))?", "", masked[before[-1][1]:start])
                        if not gap.strip():
                            body = re.sub(r"^\s*\*? ?", "", before[-1][2][3:-2], flags=re.M).strip()
                            listed = re.findall(r"^@param\s+(?:\{[^}]*\}\s*)?\[?(\w+)", body, re.M)
                            # The summary is what comes before the tags; a doc with only tags still counts.
                            doc = re.split(r"^@\w+", body, flags=re.M)[0].strip() or body
                    real = None
                    if kind != "type":
                        real = parameters(masked, start + found.end() - 1, language)
                    if language == "kotlin" and real and doc:  # KDoc may describe a parameter in the text
                        real = [p for p in real if p in listed or "[%s]" % p not in body]
                    report.check(path, number, "type" if kind == "type" else "function", name, doc, real, listed)
                break
        for c in line:
            if c == "(":
                parens += 1
            elif c == ")":
                parens = max(0, parens - 1)
            elif c == "{" and parens == 0:
                stack.append(pending or ("hidden" if "hidden" in stack else "code"))
                pending = None
            elif c == "}" and parens == 0 and stack:
                stack.pop()
            elif c == ";" and parens == 0:
                pending = None
        offset += len(line) + 1


# ---------------------------------------------------------------- command line
def source_files(targets: list[Path]):
    """Yield the files to read: named files as given, folders without tests, builds and dependencies."""
    for target in targets:
        if target.is_file():
            yield target
            continue
        for path in sorted(target.rglob("*")):
            inner = path.relative_to(target).parts
            if path.is_file() and (path.suffix in PYTHON or path.suffix in BRACE) \
                    and not SKIP_DIRS & set(inner[:-1]) and not TEST_FILE.search(path.name):
                yield path


def audit(targets: list[Path]) -> tuple[Report, int]:
    """Audit every target and return the report with the number of files read."""
    report, files = Report(), 0
    for path in source_files(targets):
        name = path.as_posix()
        if path.suffix not in PYTHON and path.suffix not in BRACE:
            report.unread.append("%s: language not supported" % name)
            continue
        if path.stat().st_size > MAX_BYTES:
            report.unread.append("%s: too large" % name)
            continue
        source = path.read_text(encoding="utf-8-sig", errors="replace")
        try:
            if path.suffix in PYTHON:
                audit_python(name, source, report)
            else:
                audit_braces(name, source, BRACE[path.suffix], report)
            files += 1
        except (SyntaxError, ValueError, RecursionError) as exc:
            report.unread.append("%s: %s" % (name, exc))
    return report, files


def main(argv: list[str] | None = None) -> int:
    """Run the command line; return 0, 1 below --fail-under, or 2 when nothing could be read."""
    ap = argparse.ArgumentParser(description="Find missing or stale code documentation.")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-under", type=float, metavar="PERCENT", help="exit 1 when less than this is documented")
    ap.add_argument("--max", type=int, default=50, help="findings listed (default 50, 0 = all)")
    opts = ap.parse_args(argv)
    targets = [Path(p) for p in opts.paths]
    missing = [str(t) for t in targets if not t.exists()]
    if missing:
        print("error: not found: %s" % ", ".join(missing), file=sys.stderr)
        return 2
    report, files = audit(targets)
    if not files:
        print("error: no readable Python, Kotlin, Java, TypeScript or JavaScript files", file=sys.stderr)
        for u in report.unread:
            print("  " + u, file=sys.stderr)
        return 2
    percent = 100.0 * report.documented / report.items if report.items else 100.0
    if opts.json:
        print(json.dumps({"files": files, "items": report.items, "documented": report.documented,
                          "percent": round(percent, 1), "findings": report.findings, "unread": report.unread},
                         indent=2))
    else:
        order = ["stale-param", "missing", "name-only", "missing-param"]
        found = sorted(report.findings, key=lambda f: (order.index(f["rule"]), f["path"], f["line"]))
        for f in found[:opts.max or None]:
            print("%-13s %s:%d  %s %s%s" % (f["rule"], f["path"], f["line"], f["kind"], f["name"],
                                            "  (%s)" % f["detail"] if f["detail"] else ""))
        if opts.max and len(found) > opts.max:
            print("... %d more (use --max 0)" % (len(found) - opts.max))
        for u in report.unread:
            print("not read      " + u)
        print("documented %d of %d public items (%.0f%%) in %d file(s); %d finding(s)"
              % (report.documented, report.items, percent, files, len(report.findings)))
    return 1 if opts.fail_under is not None and percent < opts.fail_under else 0


if __name__ == "__main__":
    sys.exit(main())
