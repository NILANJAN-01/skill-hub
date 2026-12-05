#!/usr/bin/env python3
"""Security gate for skills: flag instructions and code that a skill should never carry.

    python tools/skill_security.py              # scan skills/; exit 1 on any finding
    python tools/skill_security.py PATH ...     # scan other folders, for example a downloaded skill
    python tools/skill_security.py --json
    python tools/skill_security.py --list-rules

These are pattern checks. They catch known, blunt attacks and careless commands; they cannot prove a
skill is safe, so read a skill from an untrusted source before installing it.

Reviewed false alarms go in tools/skill_security_allow.json as {"path": ..., "rule": ..., "reason": ...}.
Test files and fixtures are skipped: they hold attack samples on purpose.

Standard library only.
"""
from __future__ import annotations

import argparse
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
