#!/usr/bin/env python3
"""Review changed code for human readability, and map who calls each changed function.

    python review_check.py scan                        # uncommitted changes (staged, unstaged and new files)
    python review_check.py scan --base main            # what this branch changed since main, plus uncommitted
    python review_check.py scan --staged               # only staged changes (for a pre-commit hook)
    python review_check.py scan src/cart.py src/       # whole files or folders, no git needed
    python review_check.py scan --format md --out review.md
    python review_check.py scan --staged --fail-on any # exit 1 on any finding (hooks and CI)
    python review_check.py config                      # print the default limits as JSON
    python review_check.py detect-tests                # guess the project's test and build commands

Each finding is marked safe (a doc or comment fix that cannot change behaviour) or risky (a rename,
split or other code change that a person should approve). Only functions and classes that overlap
changed lines are reviewed, so old code does not bury the change.

Python is read with its own parser. Kotlin, Java, TypeScript and JavaScript are read by pattern: their
findings and call map are best effort. A call map entry is "exact" only for Python when the project has
a single definition with that name. Limits come from .readability-review.json at the project root, if any.
It only reads files, except the report file named by --out. Standard library only, Python 3.8+.
The doc checks follow the same rules as code-documentation's doc_audit.py; keep the two in step.
"""
from __future__ import annotations

import argparse
import ast
import bisect
import builtins
import io
import json
import os
import re
import subprocess
import sys
import tokenize
from dataclasses import dataclass, field
from pathlib import Path

PYTHON = {".py"}
BRACE = {".kt": "kotlin", ".kts": "kotlin", ".java": "java", ".ts": "ts", ".tsx": "ts", ".js": "js",
         ".jsx": "js", ".mjs": "js"}
FAMILY = {"python": "python", "kotlin": "jvm", "java": "jvm", "ts": "js", "js": "js"}
SKIP_DIRS = {".git", "node_modules", "build", "dist", "out", "target", "venv", ".venv", "__pycache__", "vendor",
             "third_party", ".gradle", ".idea", "coverage", "fixtures"}
TEST_DIRS = {"test", "tests", "androidTest", "__tests__"}
TEST_FILE = re.compile(r"^test_.*\.py$|_test\.py$|(Test|Tests|IT)\.(java|kt)$|\.(test|spec)\.[tj]sx?$|\.d\.ts$")
MAX_BYTES = 2_000_000
MAX_FILES = 5000
CONFIG_FILE = ".readability-review.json"
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

DEFAULTS = {
    "max_function_lines": 40,
    "max_nesting": 3,
    "max_params": 5,
    "allowed_numbers": [0, 1, 2],
    "vague_names": ["data", "tmp", "temp", "foo", "bar", "baz", "obj", "val", "res", "ret", "stuff", "thing",
                    "things", "info", "handle", "handler", "process", "helper", "util", "utils", "doit",
                    "dostuff", "dowork", "func", "flag", "manager"],
    "disabled_rules": [],
}
SAFE_RULES = ["missing-doc", "name-only-doc", "stale-param", "missing-param", "comment-repeats-code"]
RISKY_RULES = ["long-function", "deep-nesting", "many-params", "flag-param", "vague-name", "magic-number"]
FILLER = {"a", "an", "the", "thi", "of", "to", "for", "and", "we", "now", "here", "i", "it", "then", "call",
          "get", "set", "return", "check", "if", "loop", "over", "each", "increment", "decrement", "create",
          "new", "initialize", "init", "variable", "value", "add", "one", "by", "from", "in", "is", "with",
          "function", "method", "class", "print", "list", "update", "assign", "store", "save", ""}


# Names that are mostly built-in functions or library methods: a call to one says little about project code.
COMMON_NAMES = set(dir(builtins)) | \
    {n for t in (str, list, dict, set, bytes) for n in dir(t) if not n.startswith("_")} | \
    {n for t in (re.compile(""), re.match("", "")) for n in dir(t) if not n.startswith("_")} | \
    {"toString", "equals", "hashCode", "size", "get", "set", "add", "map", "filter", "forEach", "push", "length",
     "println", "print", "format", "valueOf", "of", "parseInt", "includes", "join", "split", "replace", "trim",
     "sum", "run", "main", "apply", "let", "also", "use", "close", "open", "read", "write", "toList", "listOf",
     "setOf", "mapOf", "require", "check", "assertEquals", "assertTrue", "log", "then", "catch", "resolve"}


# Comments that are instructions to tools, never prose for a reader.
PRAGMA = re.compile(r"(noqa|type:|pylint:|pyright:|mypy:|fmt:|isort:|nosec|pragma|region|endregion|eslint|prettier|"
                    r"@ts-|ts-|NOSONAR|noinspection|language=|-\*-|!|todo|fixme|hack|xxx)", re.I)


class ReviewError(Exception):
    """A problem the user must fix before a review can run (bad path, git failure, bad config)."""


def words(text: str) -> list[str]:
    """Split an identifier or sentence into lower-case words, plural s removed."""
    parts = re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+", text)
    return [p.lower().rstrip("s") for p in parts]


def repeats_name(summary: str, name: str) -> bool:
    """True when a doc adds no word beyond the name (and filler such as 'the')."""
    filler = {"a", "an", "the", "thi", "function", "method", "class", "of", "to", "for", ""}
    said = set(words(summary)) - filler
    return bool(said) and said <= set(words(name))


def repeats_code(comment: str, code: str) -> bool:
    """True when a line comment only restates the identifiers of the code line under it."""
    if PRAGMA.match(comment) or re.match(r"[-=*#~_+]{3,}", comment):  # tool pragmas and section separators
        return False
    said = set(words(comment)) - set(FILLER)
    return bool(said) and len(said) <= 4 and said <= set(words(code))


def normal(name: str) -> str:
    """Lower case without underscores or trailing digits, for comparing against vague names."""
    return re.sub(r"\d+$", "", name.replace("_", "").lower())


@dataclass
class Item:
    """One function or class: where it is, what its doc says and the measures the rules look at."""
    path: str
    language: str
    kind: str                  # "function" or "class"
    name: str                  # qualified, such as Cart.total
    line: int                  # the declaration line, where findings point
    start: int                 # first line of the item, its doc comment and decorators included
    end: int
    public: bool
    doc: str | None = None
    listed: list = field(default_factory=list)     # parameter names the doc describes
    params: list | None = None                     # real parameter names, None when unreadable
    flags: list = field(default_factory=list)      # boolean parameter names
    code_lines: int = 0
    nesting: int = 0
    numbers: list = field(default_factory=list)    # (text, line) of unexplained number literals
    local_names: list = field(default_factory=list)
    head_end: int = 0          # classes: last line of the header and doc; a change below it is in a member
    positions: dict = field(default_factory=dict)  # Python: positional index of each parameter, self excluded

    @property
    def short(self) -> str:
        """The name without its class prefix."""
        return self.name.split(".")[-1]


@dataclass
class FileInfo:
    """What one source file holds: its items, every call site and its full-line comments."""
    path: str
    language: str
    items: list = field(default_factory=list)
    calls: list = field(default_factory=list)      # (called name, line)
    comments: list = field(default_factory=list)   # (line, comment text, code line under it)
    is_test: bool = False
    bare_bools: list = field(default_factory=list)  # Python: (called name, position) of each bare True/False


# ---------------------------------------------------------------- Python
BLOCKS = tuple(getattr(ast, n) for n in ("If", "For", "AsyncFor", "While", "With", "AsyncWith", "Try", "TryStar",
                                         "Match") if hasattr(ast, n))
NESTED_DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def py_nesting(nodes: list, depth: int = 0) -> int:
    """Deepest block nesting in a statement list; an elif stays at the depth of its if."""
    deepest = depth
    for node in nodes:
        if isinstance(node, NESTED_DEFS):
            continue
        if isinstance(node, BLOCKS):
            inner = depth + 1
            for name in ("body", "handlers", "finalbody", "cases"):
                deepest = max(deepest, py_nesting(getattr(node, name, None) or [], inner))
            orelse = getattr(node, "orelse", None) or []
            is_elif = isinstance(node, ast.If) and len(orelse) == 1 and isinstance(orelse[0], ast.If) \
                and orelse[0].col_offset == node.col_offset
            deepest = max(deepest, py_nesting(orelse, depth if is_elif else inner))
        elif hasattr(node, "body") and isinstance(node.body, list):  # except handlers and match cases
            deepest = max(deepest, py_nesting(node.body, depth))
    return deepest


def own_nodes(nodes: list):
    """Walk a body without entering nested functions or classes, or UPPER_CASE constant assignments."""
    stack = list(nodes)
    while stack:
        node = stack.pop()
        if isinstance(node, NESTED_DEFS):
            continue
        if isinstance(node, ast.Assign) and all(isinstance(t, ast.Name) and t.id.isupper() for t in node.targets):
            continue
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id.isupper():
            continue
        yield node
        stack.extend(ast.iter_child_nodes(node))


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


def py_function(child, item: Item, lines: list[str], allowed: set) -> None:
    """Fill in the parameters and measures of one Python function."""
    a = child.args
    positional = a.posonlyargs + a.args
    real = [x.arg for x in positional + a.kwonlyargs]
    if real[:1] in (["self"], ["cls"]) and "." in item.name:
        real = real[1:]
    item.params = real + [x.arg for x in (a.vararg, a.kwarg) if x]
    defaults = [None] * (len(positional) - len(a.defaults)) + list(a.defaults)
    skip_self = 1 if positional[:1] and positional[0].arg in ("self", "cls") and "." in item.name else 0
    for place, (arg, default) in enumerate(zip(positional, defaults)):
        item.positions[arg.arg] = place - skip_self
        note = arg.annotation
        typed_bool = (isinstance(note, ast.Name) and note.id == "bool") or \
            (isinstance(note, ast.Constant) and note.value == "bool")
        if typed_bool or (isinstance(default, ast.Constant) and isinstance(default.value, bool)):
            item.flags.append(arg.arg)
    doc_lines = set()
    first = child.body[0] if child.body else None
    if isinstance(first, ast.Expr) and isinstance(getattr(first, "value", None), ast.Constant) \
            and isinstance(first.value.value, str):
        doc_lines = set(range(first.lineno, first.end_lineno + 1))
    item.code_lines = sum(1 for n in range(child.lineno, item.end + 1)
                          if n not in doc_lines and lines[n - 1].strip()
                          and not lines[n - 1].strip().startswith("#"))
    item.nesting = py_nesting(child.body)
    seen = set()
    for node in own_nodes(child.body):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) \
                and not isinstance(node.value, bool) and abs(node.value) not in allowed:
            text = repr(node.value)
            if text not in seen:
                seen.add(text)
                item.numbers.append((text, node.lineno))
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            item.local_names.append(node.id)
    item.local_names = list(dict.fromkeys(item.params + item.local_names))


def read_python(path: str, source: str, allowed: set) -> FileInfo:
    """Parse one Python file into its functions, classes, call sites and comments."""
    tree = ast.parse(source)
    lines = source.splitlines()
    info = FileInfo(path, "python")
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            name = func.id if isinstance(func, ast.Name) else func.attr if isinstance(func, ast.Attribute) else None
            if name:
                info.calls.append((name, node.lineno))
                for place, arg in enumerate(node.args):
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, bool):
                        info.bare_bools.append((name, place))

    def visit(body, prefix, hidden):
        for child in body:
            if not isinstance(child, NESTED_DEFS):
                continue
            decorators = {getattr(d, "id", getattr(d, "attr", "")) for d in child.decorator_list}
            name = prefix + child.name
            start = min([d.lineno for d in child.decorator_list] + [child.lineno])
            is_class = isinstance(child, ast.ClassDef)
            public = not hidden and not child.name.startswith("_") \
                and not decorators & {"overload", "setter", "deleter", "override"}
            item = Item(path, "python", "class" if is_class else "function", name, child.lineno, start,
                        child.end_lineno, public, ast.get_docstring(child))
            if is_class:
                first = child.body[0]
                has_doc = isinstance(first, ast.Expr) and isinstance(getattr(first, "value", None), ast.Constant) \
                    and isinstance(first.value.value, str)
                item.head_end = first.end_lineno if has_doc else max(child.lineno, first.lineno - 1)
            else:
                item.listed = google_params(item.doc or "")
                py_function(child, item, lines, allowed)
            info.items.append(item)
            visit(child.body, name + ".", hidden or not is_class or child.name.startswith("_"))

    visit(tree.body, "", False)
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    for tok in tokens:
        if tok.type == tokenize.COMMENT and not tok.line[:tok.start[1]].strip():
            code = next((ln for ln in lines[tok.start[0]:] if ln.strip() and not ln.strip().startswith("#")), "")
            info.comments.append((tok.start[0], tok.string.lstrip("#").strip(), code))
    return info


# ---------------------------------------------------------------- Kotlin, Java, TypeScript, JavaScript
TOKEN = re.compile(r'"""(?:.|\n)*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|`(?:\\.|[^`\\])*`'
                   r'|//[^\n]*|/\*(?:.|\n)*?\*/')
MODIFIERS = r"(?:(?:public|private|protected|internal|static|final|abstract|open|sealed|data|inner|value|enum" \
            r"|annotation|suspend|inline|operator|infix|override|default|synchronized|native|async|readonly" \
            r"|export|declare|companion|tailrec|external|const|lateinit|non-sealed)\s+)*"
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
           ("method", r"^(?P<mods>" + MODIFIERS + r")(?P<name>\w+)\s*(?::[^=]+)?=\s*(?:async\s*)?(?:<[^(]*>)?"
                      r"(?=\([^()]*(?:\([^()]*\)[^()]*)*\)\s*(?::[^={]+)?=>)\("),
           ("method", r"^(?P<mods>" + MODIFIERS + r")(?:(?:get|set)\s+)?(?P<name>\w+)\s*(?:<[^(]*>)?\(")],
}
DECLARATIONS["js"] = DECLARATIONS["ts"]
KEYWORDS = {"if", "for", "while", "switch", "catch", "return", "new", "super", "this", "else", "do", "try", "when",
            "constructor", "function", "synchronized", "throw", "typeof", "await", "assert", "in", "is", "as",
            "sizeof", "yield", "foreach", "using", "lock", "fun", "val", "var", "let", "const", "import"}
OVERRIDES = re.compile(r"@Override\b(?:\s*@[\w.]+(?:\([^()]*\))?)*\s*$")
TYPE_HEAD = re.compile(r"\b(class|interface|object|enum|record|namespace)\b")
CONTINUES = ("{", ":", ",", "=", "throws", "extends", "implements", "where", ".", "?", "+", "-", "*", "&&", "||", ")")
CONSTANT_LINE = re.compile(r"\b(const|final|static)\b|\b[A-Z][A-Z0-9_]+\s*(:[^=]+)?=")
LOCALS = re.compile(r"\b(?:val|var|let|const|int|long|double|float|boolean|String|auto)\s+(\w+)\s*[:=;]")


CONTROL = re.compile(r"\b(if|else|for|foreach|while|do|when|switch|try|catch|finally|synchronized)\b")


def blank_string(text: str) -> str:
    """Blank a string literal but keep the code inside ${...} templates, so calls there are seen."""
    out, i = [], 0
    while i < len(text):
        if text.startswith("${", i):
            depth, j = 0, i + 1
            while j < len(text):
                depth += {"{": 1, "}": -1}.get(text[j], 0)
                if depth == 0:
                    break
                j += 1
            out.append("  " + text[i + 2:j] + (" " if j < len(text) else ""))
            i = j + 1
            continue
        out.append("\n" if text[i] == "\n" else " ")
        i += 1
    return "".join(out)[:len(text)]


def mask(source: str) -> tuple[str, list[tuple[int, int, str]]]:
    """Blank out strings and comments, keeping offsets; return the doc comments as (start, end, text)."""
    docs = []

    def blank(match):
        text = match.group(0)
        if text.startswith("/**") and len(text) > 4:
            docs.append((match.start(), match.end(), text))
        if text[:1] in "\"`" and "${" in text:
            return blank_string(text)
        return re.sub(r"[^\n]", " ", text)

    return TOKEN.sub(blank, source), docs


def split_params(masked: str, open_paren: int) -> tuple[list[str], int] | None:
    """The raw parameter texts of the list starting at open_paren, and the offset of its closing paren."""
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
                parts.append(current)
                return [p for p in parts if p.strip()], i
        elif c == "<":
            angle += 1
        elif c == ">" and masked[i - 1] not in "-=":
            angle -= 1
        elif c == "," and depth == 1 and angle <= 0:
            parts.append(current)
            current = ""
            continue
        current += c
    return None


def param_name(part: str, language: str) -> str | None:
    """The name in one parameter text, or None when it cannot be read."""
    part = re.sub(r"@\w+(\([^)]*\))?", " ", part).strip()
    if language == "java":
        found = re.search(r"(\w+)\s*(\[\])*$", part)
    else:
        if part[:1] in "{[":
            return None
        found = re.match(r"(?:(?:public|private|protected|readonly|vararg|noinline|crossinline|val|var)\s+)*"
                         r"(?:\.\.\.)?(\w+)", part)
    return found.group(1) if found else None


def match_brace(masked: str, open_at: int) -> int:
    """Offset of the brace that closes the one at open_at (end of text when unbalanced)."""
    depth = 0
    for i in range(open_at, len(masked)):
        if masked[i] == "{":
            depth += 1
        elif masked[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    return len(masked) - 1


def next_line_continues(masked: str, newline: int) -> bool:
    """Whether the first non-blank line after this newline continues the declaration."""
    rest = masked[newline + 1:]
    stripped = rest.lstrip()
    return stripped.startswith(CONTINUES) and not stripped.startswith("{}")


def find_extent(masked: str, i: int) -> tuple[int, int | None, int | None]:
    """From the start of a declaration's signature, find (end offset, body open, body close).

    The body is a brace block, an expression after = or =>, or nothing (abstract and interface members).
    """
    depth = 0
    while i < len(masked):
        c = masked[i]
        if c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        elif depth == 0 and c == "{":
            close = match_brace(masked, i)
            return close, i, close
        elif depth == 0 and c == ";":
            return i, None, None
        elif depth == 0 and c == "=" and masked[i + 1:i + 2] != "=" and masked[i - 1:i] not in "!<>=":
            j = i + 2 if masked[i + 1:i + 2] == ">" else i + 1
            while j < len(masked) and masked[j].isspace():
                j += 1
            if j < len(masked) and masked[j] == "{":
                close = match_brace(masked, j)
                return close, j, close
            return expression_end(masked, j), None, None
        elif depth == 0 and c == "\n" and not next_line_continues(masked, i):
            return i, None, None
        i += 1
    return len(masked) - 1, None, None


def expression_end(masked: str, i: int) -> int:
    """End of an expression body: a ; or a line end at bracket depth 0 that the next line does not continue."""
    depth = 0
    while i < len(masked):
        c = masked[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth < 0:
                return i
        elif depth == 0 and (c == ";" or (c == "\n" and not next_line_continues(masked, i))):
            return i
        i += 1
    return len(masked) - 1


def brace_measures(item: Item, body: str, first_line: int, allowed: set) -> None:
    """Fill in nesting, unexplained numbers and local names from a function body (masked text).

    Nesting counts only control blocks (if, for, while, when, try ...), not lambdas or object literals.
    """
    opened: list[bool] = []  # one entry per open brace: is it a control block?
    depth = deepest = 0
    line_start = 0
    for i, c in enumerate(body):
        if c == "\n":
            line_start = i + 1
        elif c == "{":
            before = re.split(r"[{};]", body[line_start:i])[-1]
            own_body = not opened and body.lstrip().startswith("{")  # the function's own brace never counts
            control = not own_body and CONTROL.search(before) is not None
            opened.append(control)
            depth += control
            deepest = max(deepest, depth)
        elif c == "}" and opened:
            depth -= opened.pop()
    item.nesting = deepest
    seen = set()
    for offset, text in enumerate(body.split("\n")):
        if CONSTANT_LINE.search(text):
            continue
        for number in re.findall(r"(?<![\w.$])(\d+(?:\.\d+)?)[fFLdD]?\b", text):
            value = float(number)
            if value not in allowed and number not in seen:
                seen.add(number)
                item.numbers.append((number, first_line + offset))
    item.local_names = list(dict.fromkeys((item.params or []) + LOCALS.findall(body)))


def read_braces(path: str, source: str, language: str, allowed: set) -> FileInfo:
    """Read one Kotlin, Java, TypeScript or JavaScript file by pattern."""
    masked, docs = mask(source)
    info = FileInfo(path, language)
    starts = [0] + [m.end() for m in re.finditer("\n", masked)]

    def line_of(offset):
        return bisect.bisect_right(starts, offset)

    stack: list[tuple[str, str]] = []  # one (role, name) per open brace; role: exported/interface/type/hidden/code
    pending = None
    parens = 0
    declared = set()
    for number, line in enumerate(masked.split("\n"), 1):
        stripped = line.strip()
        offset = starts[number - 1]
        start = offset + len(line) - len(line.lstrip())
        if stripped and parens == 0 and all(role != "code" for role, _ in stack):
            text = re.sub(r"^(@[\w.]+(\([^)]*\))?\s*)+", "", stripped)
            start += len(stripped) - len(text)
            companion = re.match(r"^(?P<mods>(?:\w+\s+)*)companion\s+object\b\s*(?=[:{]|$)", text)
            if language == "kotlin" and companion:
                pending = ("hidden" if "private" in companion.group("mods").split() else "type", "Companion")
            for kind, pattern in DECLARATIONS[language]:
                if kind == "method" and not stack:
                    continue
                found = re.match(pattern, text)
                if not found or found.group("name") in KEYWORDS or text.startswith(("new ", "return ")):
                    continue
                name, mods = found.group("name"), found.group("mods") or ""
                roles = [role for role, _ in stack]
                public = is_public(language, mods, roles, kind) and "hidden" not in roles \
                    and not name.startswith("_")
                if language == "java" and OVERRIDES.search(masked[max(0, start - 500):start]):
                    public = False  # an override inherits the documentation of what it overrides
                prefix = ".".join(n for role, n in stack if n)
                qualified = prefix + "." + name if prefix else name
                is_type = kind == "type" and TYPE_HEAD.search(text[:found.end()]) is not None
                if is_type:
                    if not public:
                        role = "hidden"
                    elif "interface" in text[:found.end()]:
                        role = "interface"
                    else:
                        role = "exported" if "export" in mods.split() or "exported" in roles else "type"
                    pending = (role, name)
                is_constructor = language == "java" and kind == "function" and \
                    re.match(r"^" + MODIFIERS + re.escape(name) + r"\s*\(", text) is not None
                declared.add((number, name))
                item = Item(path, language, "class" if kind == "type" else "function", qualified, number, number,
                            number, public and not is_constructor)
                before = [d for d in docs if d[1] <= start]
                if before:
                    gap = re.sub(r"@[\w.]+(\([^()]*\))?", "", masked[before[-1][1]:start])
                    if not gap.strip():
                        body = re.sub(r"^\s*\*? ?", "", before[-1][2][3:-2], flags=re.M).strip()
                        item.listed = re.findall(r"^@param\s+(?:\{[^}]*\}\s*)?\[?(\w+)", body, re.M)
                        item.doc = re.split(r"^@\w+", body, flags=re.M)[0].strip() or body
                        item.start = line_of(before[-1][0])
                        if language == "kotlin":  # KDoc may describe a parameter in the text as [name]
                            item.listed += [p for p in re.findall(r"\[(\w+)\]", item.doc) if p not in item.listed]
                sig = start + found.end()
                if kind != "type":
                    split = split_params(masked, sig - 1)
                    if split:
                        parts, sig = split
                        names = [param_name(p, language) for p in parts]
                        item.params = None if None in names else [n for n in names if n != "this"]
                        item.flags = [n for n, p in zip(names, parts)
                                      if n and re.search(r"\b[Bb]oolean\b|=\s*(true|false)\b", p)]
                        sig += 1
                end, body_open, body_close = find_extent(masked, sig)
                item.end = line_of(end)
                item.head_end = line_of(body_open) if body_open is not None else item.end
                if kind != "type":
                    item.code_lines = sum(1 for ln in masked[starts[number - 1]:end + 1].split("\n") if ln.strip())
                    body_text = masked[body_open:body_close + 1] if body_open is not None else masked[sig:end + 1]
                    brace_measures(item, body_text, line_of(body_open if body_open is not None else sig), allowed)
                info.items.append(item)
                break
        for c in line:
            if c == "(":
                parens += 1
            elif c == ")":
                parens = max(0, parens - 1)
            elif c == "{" and parens == 0:
                roles = [role for role, _ in stack]
                stack.append(pending or ("hidden" if "hidden" in roles else "code", ""))
                pending = None
            elif c == "}" and parens == 0 and stack:
                stack.pop()
            elif c == ";" and parens == 0:
                pending = None
    for found in re.finditer(r"(?<!function )(?<!fun )\b([A-Za-z_$][\w$]*)\s*\(", masked):
        name, number = found.group(1), line_of(found.start())
        if name not in KEYWORDS and (number, name) not in declared:
            info.calls.append((name, number))
    lines = masked.split("\n")
    for found in TOKEN.finditer(source):
        if not found.group(0).startswith("//") or source[starts[line_of(found.start()) - 1]:found.start()].strip():
            continue
        number = line_of(found.start())
        code = next((ln for ln in lines[number:] if ln.strip()), "")
        info.comments.append((number, found.group(0)[2:].strip(), code))
    return info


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


# ---------------------------------------------------------------- project and git
def git(root: Path, *args: str) -> str:
    """Run git in root and return its output; raise ReviewError when it fails."""
    try:
        done = subprocess.run(["git", "-c", "core.quotepath=off"] + list(args), cwd=str(root), capture_output=True,
                              text=True, encoding="utf-8", errors="replace")
    except OSError as exc:
        raise ReviewError("git could not be run: %s" % exc)
    if done.returncode:
        raise ReviewError("git %s failed: %s" % (" ".join(args), done.stderr.strip()))
    return done.stdout


def git_root(where: Path) -> Path | None:
    """The top folder of the git work tree holding where, or None outside git."""
    try:
        return Path(git(where, "rev-parse", "--show-toplevel").strip())
    except ReviewError:
        return None


@dataclass
class Change:
    """What changed in one file: added or edited line numbers (None: the whole file is new), and the
    lines after which something was only deleted."""
    lines: set | None
    deleted_after: set = field(default_factory=set)

    def touches(self, first: int, last: int) -> bool:
        """Whether the change touches lines first..last (a deletion counts when it is inside them)."""
        if self.lines is None:
            return True
        return any(first <= n <= last for n in self.lines) or any(first <= n < last for n in self.deleted_after)

    def covers(self, first: int, last: int) -> bool:
        """Whether every line first..last is new or edited, so the item is new rather than changed."""
        return self.lines is None or all(n in self.lines for n in range(first, last + 1))


def changed_lines(root: Path, base: str | None, staged: bool) -> dict:
    """Map each changed source file under root (path relative to root) to its Change."""
    if staged:
        against = ["--cached"]
    else:
        has_head = subprocess.run(["git", "rev-parse", "--verify", "-q", "HEAD"], cwd=str(root),
                                  capture_output=True).returncode == 0
        if base:
            against = [git(root, "merge-base", base, "HEAD").strip()]
        else:
            against = ["HEAD" if has_head else EMPTY_TREE]
    # --relative keeps paths relative to root and limits the diff to it, so root may be a subfolder.
    out = git(root, "diff", *against, "--relative", "-U0", "--no-color", "--no-ext-diff", "--src-prefix=a/",
              "--dst-prefix=b/", "--diff-filter=AMR")
    changes: dict = {}
    current = None
    for line in out.splitlines():
        if line.startswith("+++ "):
            target = line[4:].strip().strip('"')
            current = None if target == "/dev/null" else target[2:]
            if current:
                changes.setdefault(current, Change(set()))
        elif line.startswith("@@") and current:
            found = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)
            if found:
                first, count = int(found.group(1)), int(found.group(2) or 1)
                if count:
                    changes[current].lines.update(range(first, first + count))
                else:  # lines were only removed, after line first
                    changes[current].deleted_after.add(first)
    if not staged:
        for path in git(root, "ls-files", "--others", "--exclude-standard").splitlines():
            changes[path] = Change(None)
    return {p: change for p, change in changes.items() if (Path(p).suffix in PYTHON or Path(p).suffix in BRACE)
            and not SKIP_DIRS & set(Path(p).parts[:-1])}


def is_test_path(rel: str) -> bool:
    """Whether a relative path is test code: a test file name or a test folder."""
    parts = Path(rel).parts
    return bool(TEST_FILE.search(parts[-1])) or bool(TEST_DIRS & set(parts[:-1]))


def walk_sources(folder: Path, skip: set = SKIP_DIRS):
    """Yield the source files under folder, never entering build, dependency or skipped folders."""
    for here, dirs, files in os.walk(str(folder)):
        dirs[:] = sorted(d for d in dirs if d not in skip and not d.startswith("."))
        for name in sorted(files):
            if Path(name).suffix in PYTHON or Path(name).suffix in BRACE:
                yield Path(here) / name


def project_files(root: Path, in_git: bool) -> tuple[list[str], bool]:
    """Every source file of the project, relative to root, without builds or dependencies; and whether the
    list was cut at MAX_FILES."""
    if in_git:
        listed = git(root, "ls-files", "--cached", "--others", "--exclude-standard").splitlines()
    else:
        listed = [p.relative_to(root).as_posix() for p in walk_sources(root)]
    files = sorted(p for p in listed if (Path(p).suffix in PYTHON or Path(p).suffix in BRACE)
                   and not SKIP_DIRS & set(Path(p).parts[:-1]))
    return files[:MAX_FILES], len(files) > MAX_FILES


def read_file(root: Path, rel: str, allowed: set, unread: list) -> FileInfo | None:
    """Read and parse one source file; note why when it cannot be read."""
    path = root / rel
    try:
        if path.stat().st_size > MAX_BYTES:
            unread.append("%s: too large" % rel)
            return None
        source = path.read_text(encoding="utf-8-sig", errors="replace")
        if path.suffix in PYTHON:
            info = read_python(rel, source, allowed)
        else:
            info = read_braces(rel, source, BRACE[path.suffix], allowed)
    except (OSError, SyntaxError, ValueError, RecursionError, tokenize.TokenError) as exc:
        unread.append("%s: %s" % (rel, str(exc).splitlines()[0] if str(exc) else type(exc).__name__))
        return None
    info.is_test = is_test_path(rel)
    return info


def load_config(root: Path, explicit: str | None) -> dict:
    """The defaults overlaid with the project's config file (or the one named on the command line)."""
    config = json.loads(json.dumps(DEFAULTS))
    path = Path(explicit) if explicit else root / CONFIG_FILE
    if not path.is_file():
        if explicit:
            raise ReviewError("config not found: %s" % explicit)
        return config
    try:
        given = json.loads(path.read_text(encoding="utf-8-sig"))
    except ValueError as exc:
        raise ReviewError("%s is not valid JSON: %s" % (path, exc))
    if not isinstance(given, dict):
        raise ReviewError("%s must hold a JSON object" % path)
    unknown = set(given) - set(DEFAULTS) - {"extra_vague_names"}
    if unknown:
        raise ReviewError("%s: unknown setting(s): %s" % (path, ", ".join(sorted(unknown))))
    for key, value in given.items():
        if key.startswith("max_"):
            ok = isinstance(value, int) and not isinstance(value, bool) and value >= 0
            want = "a whole number of 0 or more"
        elif key == "allowed_numbers":
            ok = isinstance(value, list) and all(isinstance(v, (int, float)) and not isinstance(v, bool)
                                                 for v in value)
            want = "a list of numbers"
        else:
            ok = isinstance(value, list) and all(isinstance(v, str) for v in value)
            want = "a list of strings"
        if not ok:
            raise ReviewError("%s: %s must be %s" % (path, key, want))
    bad_rules = set(given.get("disabled_rules", [])) - set(SAFE_RULES + RISKY_RULES)
    if bad_rules:
        raise ReviewError("%s: unknown rule(s) in disabled_rules: %s (rules: %s)"
                          % (path, ", ".join(sorted(bad_rules)), ", ".join(SAFE_RULES + RISKY_RULES)))
    config.update({k: v for k, v in given.items() if k != "extra_vague_names"})
    config["vague_names"] = list(config["vague_names"]) + list(given.get("extra_vague_names", []))
    return config


# ---------------------------------------------------------------- review
def review_item(item: Item, config: dict, add) -> None:
    """Apply every rule to one changed function or class."""
    kind = "class" if item.kind == "class" else "function"
    if item.public:
        if not item.doc or not item.doc.strip():
            add("missing-doc", item, "%s %s has no doc comment" % (kind, item.name))
        else:
            summary = re.split(r"\n\s*\n", item.doc.strip())[0]
            if repeats_name(summary, item.short):
                add("name-only-doc", item, "doc only repeats the name: %s" % summary.splitlines()[0][:70])
            if item.listed and item.params is not None:
                for extra in [p for p in item.listed if p not in item.params]:
                    add("stale-param", item, "doc describes '%s', which is not a parameter" % extra)
                for absent in [p for p in item.params if p not in item.listed]:
                    add("missing-param", item, "doc lists parameters but leaves out '%s'" % absent)
    vague = {normal(v) for v in config["vague_names"]}
    if normal(item.short) in vague:
        add("vague-name", item, "%s name '%s' does not say what it does" % (kind, item.short))
    if item.kind != "function":
        return
    if item.code_lines > config["max_function_lines"]:
        add("long-function", item, "%d lines; limit %d" % (item.code_lines, config["max_function_lines"]))
    if item.nesting > config["max_nesting"]:
        add("deep-nesting", item, "nested %d deep; limit %d" % (item.nesting, config["max_nesting"]))
    if item.params is not None and len(item.params) > config["max_params"]:
        add("many-params", item, "%d parameters; limit %d" % (len(item.params), config["max_params"]))
    setter = re.match(r"(set|enable|disable|toggle|with|use)([A-Z_]|$)", item.short) and len(item.params or []) == 1
    for flag in [] if setter else item.flags:  # a setter's one boolean is its value, not a mode switch
        add("flag-param", item, "boolean parameter '%s' switches behaviour; callers pass a bare true/false" % flag)
    poor = [n for n in item.local_names if normal(n) in vague and n != item.short]
    if poor:
        add("vague-name", item, "unclear variable or parameter name(s): %s" % ", ".join(poor))
    if item.numbers:
        shown = ", ".join("%s (line %d)" % n for n in item.numbers[:5])
        add("magic-number", item, "unnamed number(s): %s" % shown)


def call_map(item: Item, index: dict, definitions: dict) -> dict:
    """Who calls the item and which project functions it calls, with how sure the answer is."""
    family = FAMILY[item.language]
    callers = []
    for info in index.values():
        if FAMILY[info.language] != family:
            continue
        for name, line in info.calls:
            if name != item.short:
                continue
            inside = [i for i in info.items if i.kind == "function" and i.line <= line <= i.end]
            enclosing = max(inside, key=lambda i: i.line).name if inside else "(top level)"
            callers.append({"path": info.path, "line": line, "in": enclosing, "test": info.is_test})
    owner = index[item.path]
    own = [name for name, line in owner.calls if item.line <= line <= item.end and name != item.short]
    callees = []
    for name in dict.fromkeys(own):
        where = definitions.get((family, name)) or []
        local = [w for w in where if w[0] == item.path]
        if local or (where and name not in COMMON_NAMES):  # a common name is usually the library one
            callees.append({"name": name, "defined": ["%s:%d" % w for w in (local or where)[:2]]})
    count = len(definitions.get((family, item.short), []))
    if item.short in COMMON_NAMES:
        sure = "best effort (common name: calls to library functions of that name are counted too)"
    elif item.language != "python":
        sure = "best effort (read by pattern)"
    elif count > 1:
        sure = "best effort (%d definitions named %s)" % (count, item.short)
    else:
        sure = "exact"
    return {"callers": callers, "callees": callees, "confidence": sure}


def run_scan(opts) -> tuple[dict, int]:
    """Collect the changed items, apply the rules and build the call map; return (result, exit code)."""
    targets = [Path(p) for p in opts.paths]
    missing = [str(t) for t in targets if not t.exists()]
    if missing:
        raise ReviewError("not found: %s" % ", ".join(missing))
    if opts.root:
        root = Path(opts.root).resolve()
        if not root.is_dir():
            raise ReviewError("--root is not a folder: %s" % opts.root)
    else:
        where = targets[0].resolve() if targets else Path.cwd()
        top = git_root(where if where.is_dir() else where.parent)
        root = top or Path(os.path.commonpath([str(t.resolve()) for t in targets] or [str(Path.cwd())]))
        root = root if root.is_dir() else root.parent
    in_git = git_root(root) is not None  # git commands run in root, so a subfolder of a repo works too
    explicit = set()
    if targets:
        scope = "whole files: " + ", ".join(opts.paths)
        changes = {}
        for target in targets:
            if target.is_file():
                found = [target]
            else:
                found = [p for p in walk_sources(target, SKIP_DIRS | TEST_DIRS) if not TEST_FILE.search(p.name)]
            for path in found:
                try:
                    rel = Path(os.path.relpath(str(path.resolve()), str(root))).as_posix()
                except ValueError:  # another drive on Windows
                    raise ReviewError("%s is outside the project folder %s; pass --root" % (path, root))
                changes[rel] = Change(None)
                if target.is_file():
                    explicit.add(rel)  # a test file named on purpose is reviewed too
    else:
        if not in_git:
            raise ReviewError("not inside a git repository; name the files or folders to review")
        changes = changed_lines(root, opts.base, opts.staged)
        if opts.staged:
            scope = "staged changes"
        elif opts.base:
            scope = "changes since %s, plus uncommitted" % opts.base
        else:
            scope = "uncommitted changes"
    config = load_config(root, opts.config)
    allowed = {float(n) for n in config["allowed_numbers"]}
    disabled = set(config["disabled_rules"])
    unread: list = []
    listed, cut = project_files(root, in_git)
    if cut:
        unread.append("project has over %d source files: only the first %d were searched for callers"
                      % (MAX_FILES, MAX_FILES))
    index = {}
    for rel in dict.fromkeys(listed + [r for r in changes if not r.startswith("..")]):
        if (root / rel).is_file():
            info = read_file(root, rel, allowed, unread)
            if info:
                index[rel] = info
    definitions: dict = {}
    for info in index.values():
        for item in info.items:
            definitions.setdefault((FAMILY[info.language], item.short), []).append((info.path, item.line))

    findings, reviewed = [], []

    def add(rule, item, detail):
        if rule not in disabled:
            findings.append({"path": item.path, "line": item.line, "rule": rule,
                             "fix": "safe" if rule in SAFE_RULES else "risky", "name": item.name, "detail": detail})

    myself = Path(__file__).resolve()
    for rel, change in changes.items():
        info = index.get(rel)
        if info is None or (info.is_test and rel not in explicit) or (root / rel).resolve() == myself:
            continue  # tests unless named, and this checker when it is copied into the project
        for item in info.items:
            # A class counts as changed only when its header or doc changed, not when one of its methods did.
            last = item.head_end if item.kind == "class" and item.head_end else item.end
            if not change.touches(item.start, last):
                continue
            if item.language == "python" and item.flags:
                # A Python flag is a problem only where a caller passes a bare True/False; by keyword it reads well.
                bare = {place for other in index.values() for name, place in other.bare_bools if name == item.short}
                item.flags = [f for f in item.flags if item.positions.get(f) in bare]
            review_item(item, config, add)
            entry = {"path": rel, "line": item.line, "name": item.name, "kind": item.kind,
                     "status": "new" if change.covers(item.start, item.end) else "changed",
                     "summary": item.doc.strip().splitlines()[0] if item.doc and item.doc.strip() else ""}
            if not item.short.startswith("__"):
                entry.update(call_map(item, index, definitions))
            reviewed.append(entry)
        for number, text, code in info.comments:
            if change.touches(number, number) and repeats_code(text, code):
                findings.append({"path": rel, "line": number, "rule": "comment-repeats-code", "fix": "safe",
                                 "name": "", "detail": "comment repeats the code under it: %s" % text[:60]})
    findings = [f for f in findings if f["rule"] not in disabled]
    order = SAFE_RULES + RISKY_RULES
    findings.sort(key=lambda f: (f["path"], f["line"], order.index(f["rule"])))
    result = {"scope": scope, "root": root.as_posix(), "files": sorted({e["path"] for e in reviewed}),
              "items": reviewed, "findings": findings, "unread": unread, "config": config}
    if opts.only:  # the other kind is left out of the report and of --fail-on
        result["findings"] = findings = [f for f in findings if f["fix"] == opts.only]
    fail = {"any": {"safe", "risky"}, "safe": {"safe"}, "risky": {"risky"}}.get(opts.fail_on, set())
    return result, (1 if any(f["fix"] in fail for f in findings) else 0)


# ---------------------------------------------------------------- output
def caller_text(entry: dict, limit: int = 8) -> str:
    """One line listing the callers of a reviewed item."""
    callers = entry.get("callers", [])
    if not callers:
        return "no callers found (an entry point, called by a framework or by reflection, or unused)"
    shown = ["%s:%d in %s%s" % (c["path"], c["line"], c["in"], " (test)" if c["test"] else "")
             for c in callers[:limit]]
    more = " ... and %d more" % (len(callers) - limit) if len(callers) > limit else ""
    return "; ".join(shown) + more


def format_text(result: dict, call_map_shown: bool = True) -> str:
    """The compact report printed by default; without the call map for hooks."""
    safe = sum(1 for f in result["findings"] if f["fix"] == "safe")
    out = ["code-readability-review: %s; %d file(s), %d changed function(s) and class(es); %d safe, %d risky finding(s)"
           % (result["scope"], len(result["files"]), len(result["items"]), safe, len(result["findings"]) - safe)]
    for f in result["findings"]:
        out.append("%-5s %-20s %s:%d  %s" % (f["fix"], f["rule"], f["path"], f["line"], f["detail"]))
    if result["items"] and call_map_shown:
        out.append("call map:")
    for e in result["items"] if call_map_shown else []:
        if "callers" not in e:
            continue
        out.append("  %s %s (%s:%d, %s) [%s]" % (e["kind"], e["name"], e["path"], e["line"], e["status"],
                                                e["confidence"]))
        out.append("    called by: " + caller_text(e))
        if e["callees"]:
            out.append("    calls: " + ", ".join(c["name"] for c in e["callees"]))
    for u in result["unread"]:
        out.append("not read: " + u)
    return "\n".join(out)


def format_markdown(result: dict) -> str:
    """The reviewer report: summary, reviewer guide with call map, findings table and verification."""
    safe = sum(1 for f in result["findings"] if f["fix"] == "safe")
    risky = len(result["findings"]) - safe
    out = ["# Code readability review", "",
           "**Scope:** %s  " % result["scope"],
           "**Reviewed:** %d file(s), %d function(s) and class(es)  " % (len(result["files"]), len(result["items"])),
           "**Findings:** %d safe, %d risky" % (safe, risky), "",
           "## Reviewer guide", "",
           "<!-- For each file: what it does now and why it changed, in one or two sentences. -->", ""]
    for path in result["files"]:
        out.append("### `%s`" % path)
        out.append("")
        for e in [e for e in result["items"] if e["path"] == path]:
            summary = e["summary"] or "_no doc comment_"
            out.append("- **`%s`** (%s, %s, line %d): %s" % (e["name"], e["kind"], e["status"], e["line"], summary))
            if "callers" in e:
                out.append("  - Called by: %s. _%s_" % (caller_text(e), e["confidence"]))
                if e["callees"]:
                    out.append("  - Calls: " + ", ".join("`%s` (%s)" % (c["name"], c["defined"][0])
                                                        for c in e["callees"]))
        out.append("")
    out += ["## Findings", ""]
    if result["findings"]:
        out += ["| Where | Rule | Fix | Status | What |", "|---|---|---|---|---|"]
        for f in result["findings"]:
            out.append("| `%s:%d` | %s | %s | open | %s |" % (f["path"], f["line"], f["rule"], f["fix"],
                                                             f["detail"].replace("|", "\\|")))
    else:
        out.append("No findings.")
    if result["unread"]:
        out += ["", "Not read: " + "; ".join(result["unread"])]
    out += ["", "## Verification", "", "<!-- Commands run after fixing (checker, tests, build) and their results. -->",
            ""]
    return "\n".join(out)


# ---------------------------------------------------------------- test command detection
def detect_tests(root: Path) -> list[dict]:
    """Guess the commands that test or build the project, from the files at its root."""
    found = []

    def has(name):
        return (root / name).is_file()

    def text(name):
        try:
            return (root / name).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""

    if has("gradlew") or has("gradlew.bat"):
        found.append({"command": "./gradlew test  (Windows: gradlew.bat test)", "why": "Gradle wrapper"})
    elif has("build.gradle") or has("build.gradle.kts"):
        found.append({"command": "gradle test", "why": "Gradle build file"})
    if has("pom.xml"):
        found.append({"command": "mvn -q test", "why": "Maven pom.xml"})
    if has("package.json"):
        try:
            scripts = json.loads(text("package.json")).get("scripts", {})
        except ValueError:
            scripts = {}
        if "test" in scripts and "no test specified" not in scripts["test"]:
            found.append({"command": "npm test", "why": "package.json test script"})
        for name in ("typecheck", "build", "lint"):
            if name in scripts:
                found.append({"command": "npm run " + name, "why": "package.json %s script" % name})
    pytest_marks = has("pytest.ini") or has("conftest.py") or "[tool.pytest" in text("pyproject.toml") \
        or "[tool:pytest]" in text("setup.cfg") or "[pytest]" in text("tox.ini")
    if pytest_marks:
        found.append({"command": "python -m pytest", "why": "pytest configuration"})
    else:
        tests = [p for p in walk_sources(root) if p.suffix == ".py" and TEST_FILE.search(p.name)]
        if tests:
            folder = os.path.relpath(str(tests[0].parent), str(root))
            found.append({"command": 'python -m unittest discover -s "%s" -p "test_*.py"' % Path(folder).as_posix(),
                          "why": "%d Python test file(s), first in %s" % (len(tests), Path(folder).as_posix())})
    if has("go.mod"):
        found.append({"command": "go test ./...", "why": "go.mod"})
    if has("Cargo.toml"):
        found.append({"command": "cargo test", "why": "Cargo.toml"})
    if re.search(r"^test\s*:", text("Makefile"), re.M):
        found.append({"command": "make test", "why": "Makefile test target"})
    return found


# ---------------------------------------------------------------- command line
def main(argv: list[str] | None = None) -> int:
    """Run the command line; return 0, 1 when --fail-on finds something, or 2 on an error."""
    ap = argparse.ArgumentParser(description="Review changed code for human readability and map its callers.")
    sub = ap.add_subparsers(dest="command")
    scan = sub.add_parser("scan", help="review changed (or named) code")
    scan.add_argument("paths", nargs="*", help="files or folders to review whole; default: the git changes")
    scan.add_argument("--base", help="review what changed since this branch or commit (merge base), plus uncommitted")
    scan.add_argument("--staged", action="store_true", help="review only staged changes")
    scan.add_argument("--root", help="project folder (default: the git top folder)")
    scan.add_argument("--config", help="limits file (default: %s at the project root)" % CONFIG_FILE)
    scan.add_argument("--format", choices=["text", "md", "json"], default="text")
    scan.add_argument("--out", help="also write the Markdown report to this file")
    scan.add_argument("--only", choices=["safe", "risky"], help="report only findings of this kind")
    scan.add_argument("--no-call-map", action="store_true", help="leave the call map out of the text report")
    scan.add_argument("--fail-on", choices=["any", "safe", "risky"], help="exit 1 when a finding of this kind exists")
    sub.add_parser("config", help="print the default limits (save as %s to change them)" % CONFIG_FILE)
    tests = sub.add_parser("detect-tests", help="guess the project's test and build commands")
    tests.add_argument("--root", default=".")
    tests.add_argument("--json", action="store_true")
    opts = ap.parse_args(argv)
    if opts.command == "config":
        print(json.dumps(DEFAULTS, indent=2))
        return 0
    if opts.command == "detect-tests":
        found = detect_tests(Path(opts.root))
        if opts.json:
            print(json.dumps(found, indent=2))
        elif not found:
            print("no test or build command found; ask the user which command proves the code still works")
        else:
            for f in found:
                print("%-50s  # %s" % (f["command"], f["why"]))
        return 0
    if opts.command != "scan":
        ap.print_help()
        return 2
    if opts.staged and (opts.base or opts.paths):
        print("error: --staged cannot be combined with --base or paths", file=sys.stderr)
        return 2
    try:
        result, code = run_scan(opts)
    except ReviewError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    if opts.format == "json":
        print(json.dumps(result, indent=2))
    elif opts.format == "md":
        print(format_markdown(result))
    else:
        print(format_text(result, not opts.no_call_map))
    if opts.out:
        try:
            Path(opts.out).write_text(format_markdown(result) + "\n", encoding="utf-8")
        except OSError as exc:
            print("error: cannot write %s: %s" % (opts.out, exc), file=sys.stderr)
            return 2
    return code


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    sys.exit(main())
