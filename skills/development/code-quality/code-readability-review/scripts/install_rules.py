#!/usr/bin/env python3
"""Make every coding agent in a project follow the readability rules while it writes code, not only on review.

    python install_rules.py status  [--project DIR]
    python install_rules.py install [--project DIR] [--vendor DIR] [--hook] [--also FILE ...] [--yes]
    python install_rules.py remove  [--project DIR] [--hook] [--yes]

A skill loads only when a request matches it, so "write a login page" never loads a review skill. The
project's agent instruction files are read at the start of every session instead. install writes one
marked block (assets/rules-block.md) into AGENTS.md, creating it if needed, and into every other agent
instruction file the project already has unless that file just points at AGENTS.md. It copies
review_check.py into the project (default tools/) so agents, teammates, hooks and CI run the same checker.
With --hook it adds a git pre-commit hook that blocks commits whose staged changes have safe findings
(missing or stale docs): the one check an agent cannot skip. Running install again updates in place.

Nothing is written without --yes: without it the plan is printed (dry run). A file this script did not
write (a different review_check.py, someone else's pre-commit hook) is never replaced.
Python 3.8+, standard library only.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCK_FILE = os.path.join(HERE, os.pardir, "assets", "rules-block.md")
CHECKER = os.path.join(HERE, "review_check.py")
CHECKER_MARK = "Review changed code for human readability"
START = "<!-- code-readability-review:start -->"
END = "<!-- code-readability-review:end -->"
HOOK_MARK = "# code-readability-review pre-commit hook"
CENTRAL = "AGENTS.md"
# Agent-specific instruction files. Each gets the block only if it exists and does not already defer to AGENTS.md.
OTHER_FILES = ["CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md", ".windsurfrules", ".cursorrules",
               ".clinerules"]


def read(path: str) -> str | None:
    """The file's text, or None when it does not exist or cannot be read."""
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def write(path: str, text: str) -> None:
    """Write text with LF line ends, creating the folder if needed."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def render_block(check_cmd: str) -> str:
    """The marked rules block, with the checker command filled in."""
    with open(BLOCK_FILE, encoding="utf-8") as fh:
        body = fh.read().strip().replace("{check}", check_cmd)
    return "%s\n%s\n%s" % (START, body, END)


def with_block(text: str | None, block: str) -> str:
    """Text with the rules block inserted at the end, or replaced where it already is."""
    if text is None or not text.strip():
        return "# Project instructions for AI agents\n\n%s\n" % block
    start, end = text.find(START), text.find(END)
    if start >= 0 and end > start:
        return text[:start] + block + text[end + len(END):]
    return text.rstrip("\n") + "\n\n" + block + "\n"


def without_block(text: str) -> str:
    """Text with the rules block and the blank lines around it removed."""
    start, end = text.find(START), text.find(END)
    if start < 0 or end < start:
        return text
    before, after = text[:start].rstrip("\n"), text[end + len(END):].lstrip("\n")
    return (before + "\n\n" + after).strip("\n") + "\n" if after else before + "\n"


def targets(project: str, also: list | None) -> list[str]:
    """Instruction files that should carry the block, AGENTS.md first."""
    found = [CENTRAL]
    for name in OTHER_FILES:
        text = read(os.path.join(project, name))
        if text is not None and (CENTRAL not in text or START in text):
            found.append(name)
    for name in also or []:
        if name not in found:
            found.append(name)
    return found


def hooks_dir(project: str) -> str | None:
    """The git hooks folder of the project, or None outside git."""
    try:
        out = subprocess.run(["git", "rev-parse", "--git-path", "hooks"], cwd=project, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, universal_newlines=True)
    except OSError:
        return None
    if out.returncode != 0:
        return None
    path = out.stdout.strip()
    return path if os.path.isabs(path) else os.path.join(project, path)


def hook_script(checker_rel: str) -> str:
    """The pre-commit hook: block commits whose staged changes have safe (documentation) findings."""
    # Each candidate is run once: on Windows, python3 can be a store shortcut that only prints an error.
    return ("#!/bin/sh\n"
            "%s\n"
            "# Blocks commits whose staged changes lack docs or have stale docs. Bypass once: git commit --no-verify\n"
            "PY=\n"
            "for candidate in python3 python py; do\n"
            "  if \"$candidate\" -c 'import sys' >/dev/null 2>&1; then PY=$candidate; break; fi\n"
            "done\n"
            "[ -z \"$PY\" ] && { echo 'code-readability-review: python not found, skipping the check'; exit 0; }\n"
            "\"$PY\" \"%s\" scan --staged --only safe --no-call-map --fail-on safe\n"
            "status=$?\n"
            "if [ $status -eq 1 ]; then\n"
            "  echo 'code-readability-review: fix the safe findings above (docs), then commit again.'\n"
            "  exit 1\n"
            "fi\n"
            "[ $status -ne 0 ] && echo 'code-readability-review: the check could not run; commit allowed.'\n"
            "exit 0\n" % (HOOK_MARK, checker_rel))


def plan(args) -> list:
    """The (description, action) pairs that install or remove would carry out."""
    project = os.path.abspath(args.project)
    actions = []
    checker_rel = os.path.join(args.vendor, "review_check.py").replace(os.sep, "/")
    if args.command == "install":
        dest = os.path.join(project, checker_rel)
        current = read(dest)
        with open(CHECKER, encoding="utf-8") as fh:
            fresh = fh.read()
        if current != fresh:
            if current is not None and CHECKER_MARK not in current:
                raise SystemExit("refusing to overwrite %s: it is not a copy of review_check.py; pass --vendor"
                                 % checker_rel)
            actions.append(("%s %s" % ("update" if current else "copy checker to", checker_rel),
                            lambda d=dest, t=fresh: write(d, t)))
        block = render_block("python %s scan" % checker_rel)
        for name in targets(project, args.also):
            path = os.path.join(project, name)
            old = read(path)
            new = with_block(old, block)
            if new != old:
                verb = "create" if old is None else ("update block in" if START in old else "add block to")
                actions.append(("%s %s" % (verb, name), lambda p=path, t=new: write(p, t)))
        if args.hook:
            actions.extend(plan_hook(project, checker_rel))
    else:
        for name in [CENTRAL] + OTHER_FILES + (args.also or []):
            path = os.path.join(project, name)
            old = read(path)
            if old and START in old:
                actions.append(("remove block from %s" % name, lambda p=path, t=without_block(old): write(p, t)))
        hdir = hooks_dir(project)
        hook = os.path.join(hdir, "pre-commit") if hdir else None
        if args.hook and hook and HOOK_MARK in (read(hook) or ""):
            actions.append(("delete %s" % os.path.relpath(hook, project), lambda h=hook: os.remove(h)))
    return actions


def plan_hook(project: str, checker_rel: str) -> list:
    """The action that writes the pre-commit hook, or none (with a note) when it cannot or need not."""
    hdir = hooks_dir(project)
    if not hdir:
        print("note: %s is not a git repository; skipping the pre-commit hook" % project)
        return []
    hook = os.path.join(hdir, "pre-commit")
    existing = read(hook)
    script = hook_script(checker_rel)
    if existing is not None and HOOK_MARK not in existing:
        print("note: %s already exists and was not written by this script; add this line to it:\n"
              "  python %s scan --staged --only safe --no-call-map --fail-on safe || exit 1" % (os.path.relpath(hook, project), checker_rel))
        return []
    if existing == script:
        return []

    def install_hook():
        write(hook, script)
        os.chmod(hook, 0o755)

    return [("write %s" % os.path.relpath(hook, project), install_hook)]


def status(project: str, vendor: str) -> None:
    """Print which instruction files carry the block, and whether the checker and hook are in place."""
    project = os.path.abspath(project)
    print("project: %s" % project)
    for name in [CENTRAL] + OTHER_FILES:
        text = read(os.path.join(project, name))
        if text is None:
            state = "absent"
        elif START in text:
            state = "has the readability rules"
        elif name != CENTRAL and CENTRAL in text:
            state = "points at AGENTS.md (reads the rules there)"
        else:
            state = "no readability rules"
        print("  %-34s %s" % (name, state))
    checker = read(os.path.join(project, vendor, "review_check.py"))
    print("  checker %-26s %s" % (vendor + "/review_check.py", "present" if checker and CHECKER_MARK in checker
                                   else "absent"))
    hdir = hooks_dir(project)
    hook = read(os.path.join(hdir, "pre-commit")) if hdir else None
    print("  pre-commit hook: %s" % ("installed" if hook and HOOK_MARK in hook
                                     else "other hook present" if hook else "none"))


def main(argv: list | None = None) -> int:
    """Run the command line; return 0, or 2 when the project folder does not exist."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("command", choices=("status", "install", "remove"))
    ap.add_argument("--project", default=".")
    ap.add_argument("--vendor", default="tools", help="folder for the checker copy (default tools)")
    ap.add_argument("--hook", action="store_true", help="also install or remove the pre-commit hook")
    ap.add_argument("--also", nargs="*", help="extra instruction files to put the block in")
    ap.add_argument("--yes", action="store_true", help="apply the plan (default: dry run)")
    args = ap.parse_args(argv)
    if not os.path.isdir(args.project):
        print("not a folder: %s" % args.project, file=sys.stderr)
        return 2
    if args.command == "status":
        status(args.project, args.vendor)
        return 0
    actions = plan(args)
    if not actions:
        print("nothing to do: the project is already up to date")
        return 0
    print("%s:" % ("applying" if args.yes else "plan (dry run; add --yes to apply)"))
    for desc, action in actions:
        print("  - %s" % desc)
        if args.yes:
            action()
    if args.yes and args.command == "install":
        print("done. Agents read these files when a session starts: restart or reload open agent sessions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
