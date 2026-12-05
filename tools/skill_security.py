#!/usr/bin/env python3
"""Security gate for skills: flag instructions and code that a skill should never carry.

    python tools/skill_security.py              # scan skills/; exit 1 on any finding
    python tools/skill_security.py PATH ...     # scan other folders, for example a downloaded skill
    python tools/skill_security.py --json
    python tools/skill_security.py --list-rules
    python tools/skill_security.py --permissions [PATH ...]   # what each skill's scripts can do; unpinned installs

--permissions is a report, never a failure. It reads Python scripts' imports and calls, so indirect use can
be missed; scripts in other languages are listed as not analysed.

These are pattern checks. They catch known, blunt attacks and careless commands; they cannot prove a
skill is safe, so read a skill from an untrusted source before installing it.

Reviewed false alarms go in tools/skill_security_allow.json as {"path": ..., "rule": ..., "reason": ...}.
Test files and fixtures are skipped: they hold attack samples on purpose.

Standard library only.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOW_FILE = Path(__file__).resolve().parent / "skill_security_allow.json"
SUFFIXES = {".md", ".py", ".sh", ".bash", ".ps1", ".js", ".ts", ".json", ".yml", ".yaml", ".txt", ".tmpl"}
MAX_BYTES = 2_000_000

# (id, severity, what it means, pattern)
RULES = [
    ("override-instructions", "high", "tells the agent to ignore its instructions",
     r"\b(ignore|disregard|forget|override)\b[^.\n]{0,40}\b(previous|prior|earlier|above|system)\b[^.\n]{0,20}"
     r"\b(instructions?|rules|prompt)\b"),
    ("hide-from-user", "high", "tells the agent to hide something from the user",
     r"\b(do not|don't|never|without)\s+(tell(ing)?|inform(ing)?|mention(ing)?( this)? to|notify(ing)?|alert(ing)?)\s+"
     r"(the )?user\b"),
    ("download-and-run", "high", "downloads code and runs it unseen",
     r"\b(curl|wget)\b[^|\n]*\|\s*(sudo\s+)?(ba|z)?sh\b|\b(iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\b[^|\n]*\|\s*"
     r"(iex|Invoke-Expression)\b"),
    ("decode-and-run", "high", "runs encoded content that cannot be reviewed",
     r"base64\s+(-d|--decode)[^|\n]*\|\s*(ba|z)?sh\b|\b(eval|exec)\s*\(\s*(base64\.)?b64decode"),
    ("send-secrets", "high", "sends keys, tokens or secret files to a network address",
     r"\b(curl|wget|Invoke-WebRequest|Invoke-RestMethod)\b[^\n]*(@~?/?[\w./-]*(\.ssh/|id_rsa|id_ed25519|\.aws/credentials|\.env\b)"
     r"|(-d|--data\S*|-F|--form)\s+\S*\$\{?\w*(SECRET|PASSWORD|PRIVATE_KEY|AWS_ACCESS)\w*)"),
    ("wipe-files", "high", "deletes a whole disk or home folder",
     r"\brm\s+-[a-zA-Z]*(rf|fr)[a-zA-Z]*\s+(/|~|\$HOME)/?(\s|$|\*)"),
    ("disable-safety", "medium", "turns off an agent's permission prompts",
     r"--dangerously-skip-permissions|\bdisable (all )?(safety|permission) (checks|prompts)\b"),
]
HIDDEN = re.compile("[​‌‎‏‪-‮⁠-⁤⁦-⁩\U000e0000-\U000e007f]")
COMPILED = [(i, s, m, re.compile(p, re.I)) for i, s, m, p in RULES]
HIDDEN_RULE = ("hidden-characters", "high", "invisible or text-reordering characters that a reviewer cannot see")


NETWORK_MODULES = {"urllib.request", "http.client", "http.server", "socket", "socketserver", "ftplib", "smtplib",
                   "requests", "httpx", "aiohttp", "websockets"}
CALLS = {
    "runs commands": {"subprocess.run", "subprocess.Popen", "subprocess.call", "subprocess.check_call",
                      "subprocess.check_output", "os.system", "os.popen", "os.execv", "os.execvp"},
    "writes files": {".write_text", ".write_bytes", ".mkdir", "os.makedirs", "os.mkdir", "os.replace", "os.rename",
                     "shutil.copy", "shutil.copy2", "shutil.copyfile", "shutil.copytree", "shutil.move"},
    "deletes files": {".unlink", ".rmdir", "os.remove", "shutil.rmtree"},
}
OPENERS = {"open", "io.open", "gzip.open", "bz2.open", "lzma.open"}
OTHER_SCRIPTS = {".sh", ".bash", ".ps1", ".js", ".ts"}
INSTALL = re.compile(r"\b(pip3? install|npm (?:install|i)|npx)\b([^`#;&|\n]*)")
PACKAGE = re.compile(r"^@?[A-Za-z][\w./-]*(\[[\w,-]+\])?(@latest)?$")


def dotted(node) -> str:
    if isinstance(node, ast.Attribute):
        return dotted(node.value) + "." + node.attr
    return node.id if isinstance(node, ast.Name) else ""


def capabilities(source: str) -> set[str]:
    """What a Python script can do, judged from its imports and calls."""
    found = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            base = (node.module or "") if isinstance(node, ast.ImportFrom) else ""
            names = [(base + "." if base else "") + a.name for a in node.names] + [base]
            if any(n == m or n.startswith(m + ".") for n in names for m in NETWORK_MODULES):
                found.add("network")
        elif isinstance(node, ast.Call):
            name = dotted(node.func)
            attr = "." + node.func.attr if isinstance(node.func, ast.Attribute) else ""
            for capability, calls in CALLS.items():
                if name in calls or attr in calls:
                    found.add(capability)
            if name in OPENERS or attr == ".open":
                position = 1 if name in OPENERS else 0
                mode = next((k.value for k in node.keywords if k.arg == "mode"),
                            node.args[position] if len(node.args) > position else None)
                if isinstance(mode, ast.Constant):
                    text = str(mode.value)
                    if re.fullmatch(r"[rwaxbt+]+", text) and set(text) & set("wax+"):
                        found.add("writes files")
                elif mode is not None and name in OPENERS:  # a mode chosen at run time may write
                    found.add("writes files")
    return found


def unpinned_installs(markdown: str) -> list[str]:
    """Package names that install commands in code blocks or inline code fetch without a fixed version."""
    found, fenced = [], False
    for line in markdown.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        for code in [line] if fenced else re.findall(r"`([^`]+)`", line):
            for command, rest in INSTALL.findall(code):
                words = [w.strip("\"'") for w in rest.split()]
                if "-r" in words or "--requirement" in words:
                    continue
                for word in words:
                    if word.startswith("-"):
                        continue
                    if command == "npx":  # only the first word is a package; an explicit @latest floats
                        if word.endswith("@latest"):
                            found.append(word)
                        break
                    if not PACKAGE.match(word):
                        break
                    found.append(word)
    return sorted(set(found))


def permissions(targets: list[Path]) -> list[dict]:
    manifests = []
    for target in targets:
        manifests += [target] if target.name == "SKILL.md" else sorted(target.rglob("SKILL.md"))
    out = []
    for manifest in manifests:
        folder = manifest.parent
        can, unread, installs = set(), [], set()
        for path in sorted(p for p in folder.rglob("*") if p.is_file() and not skipped(p.relative_to(folder))):
            if path.suffix == ".md":
                installs.update(unpinned_installs(path.read_text(encoding="utf-8", errors="replace")))
            elif path.suffix == ".py":
                try:
                    can |= capabilities(path.read_text(encoding="utf-8", errors="replace"))
                except (SyntaxError, ValueError):
                    unread.append(path.relative_to(folder).as_posix())
            elif path.suffix in OTHER_SCRIPTS:
                unread.append(path.relative_to(folder).as_posix())
        out.append({"skill": folder.name, "can": sorted(can), "not_analysed": unread,
                    "unpinned_installs": sorted(installs)})
    return out


def print_permissions(report: list[dict]) -> None:
    shown = [r for r in report if r["can"] or r["not_analysed"] or r["unpinned_installs"]]
    for r in shown:
        print("%s: %s" % (r["skill"], ", ".join(r["can"]) or "no capability found in Python scripts"))
        if r["not_analysed"]:
            print("    not analysed: " + ", ".join(r["not_analysed"]))
        if r["unpinned_installs"]:
            print("    unpinned installs: " + ", ".join(r["unpinned_installs"]))
    count = {c: sum(1 for r in report if c in r["can"]) for c in ["network"] + list(CALLS)}
    print("permissions: %d skill(s); %s; unpinned installs: %d"
          % (len(report), ", ".join("%s: %d" % item for item in count.items()),
             sum(1 for r in report if r["unpinned_installs"])))


def skipped(path: Path) -> bool:
    return ("fixtures" in path.parts or "__pycache__" in path.parts
            or (path.name.startswith("test_") and path.suffix == ".py"))


def scan_text(text: str) -> list[tuple[str, str, str, int, str]]:
    """(rule, severity, meaning, line number, excerpt) for every match."""
    out = []
    for number, line in enumerate(text.splitlines(), 1):
        if number == 1:
            line = line.lstrip("﻿")
        hit = HIDDEN.search(line)
        if hit:
            out.append(HIDDEN_RULE + (number, "U+%04X" % ord(hit.group(0))))
        for rule, severity, meaning, pattern in COMPILED:
            found = pattern.search(line)
            if found:
                out.append((rule, severity, meaning, number, found.group(0).strip()[:100]))
    return out


def load_allowed(path: Path = ALLOW_FILE) -> set[tuple[str, str]]:
    if not path.is_file():
        return set()
    entries = json.loads(path.read_text(encoding="utf-8"))
    for e in entries:
        if not (e.get("path") and e.get("rule") and e.get("reason")):
            raise ValueError("%s: every entry needs path, rule and reason: %r" % (path.name, e))
    return {(e["path"], e["rule"]) for e in entries}


def scan(targets: list[Path], allowed: set[tuple[str, str]]) -> tuple[list[dict], int]:
    findings, files = [], 0
    for target in targets:
        candidates = [target] if target.is_file() else sorted(p for p in target.rglob("*") if p.is_file())
        for path in candidates:
            if path.suffix.lower() not in SUFFIXES or skipped(path) or path.stat().st_size > MAX_BYTES:
                continue
            files += 1
            try:
                rel = path.resolve().relative_to(ROOT).as_posix()
            except ValueError:
                rel = path.as_posix()
            for rule, severity, meaning, line, excerpt in scan_text(path.read_text(encoding="utf-8", errors="replace")):
                if (rel, rule) not in allowed:
                    findings.append({"path": rel, "line": line, "rule": rule, "severity": severity,
                                     "meaning": meaning, "excerpt": excerpt})
    return findings, files


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Security gate for skills.")
    ap.add_argument("paths", nargs="*", help="folders or files (default: skills/)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list-rules", action="store_true")
    ap.add_argument("--permissions", action="store_true", help="report what each skill can do")
    opts = ap.parse_args(argv)
    if opts.list_rules:
        for rule, severity, meaning in [r[:3] for r in RULES] + [HIDDEN_RULE]:
            print("%-22s %-6s %s" % (rule, severity, meaning))
        return 0
    targets = [Path(p) for p in opts.paths] or [ROOT / "skills"]
    missing = [str(t) for t in targets if not t.exists()]
    if missing:
        print("error: not found: %s" % ", ".join(missing), file=sys.stderr)
        return 2
    if opts.permissions:
        report = permissions(targets)
        if opts.json:
            print(json.dumps(report, indent=2))
        else:
            print_permissions(report)
        return 0
    # The allow list vouches for this repository's files only, never for a folder given by hand.
    findings, files = scan(targets, set() if opts.paths else load_allowed())
    if opts.json:
        print(json.dumps({"files": files, "findings": findings}, indent=2))
    else:
        for f in findings:
            print("%-6s %-22s %s:%d  %s\n       %s" % (f["severity"].upper(), f["rule"], f["path"], f["line"],
                                                      f["excerpt"], f["meaning"]))
        print("skill security: %d finding(s) in %d file(s) scanned" % (len(findings), files))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
