#!/usr/bin/env python3
"""Audit Dockerfiles for secrets, root users, unversioned base images and slow layer order.

    python docker_audit.py .                  # every Dockerfile in a project
    python docker_audit.py Dockerfile --json
    python docker_audit.py . --fail-on error  # for CI; also: warn

It reads the file; Docker is not needed and nothing is built. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

LEVELS = ["info", "warn", "error"]
SKIP_DIRS = {"node_modules", ".git", "dist", "build", "vendor", ".venv", "venv"}
NAME = re.compile(r"^(?:Dockerfile|Containerfile)(?:\..+)?$|\.dockerfile$", re.I)
SECRET = re.compile(r"(?i)(?:^|_)(?:password|passwd|secret|token|api_?key|private_?key|access_?key)(?:$|_)")
NOT_SECRET = re.compile(r"(?i)_(?:file|path|url|ttl|expiry|name|id)$")
INSTALL = re.compile(r"\b(?:npm (?:ci|i|install)\b(?!\s+(?:-g|--global)\b)|yarn install|pnpm (?:i|install)|pip3? install\b.*(?:-r|\.)|poetry install|"
                     r"uv sync|bundle install|composer install|go mod download|dotnet restore)\b")


def instructions(text: str) -> list:
    """[(line number, KEYWORD, rest)] with continued lines joined, comments and here-documents removed."""
    out, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        if not lines[i].strip() or lines[i].lstrip().startswith("#"):
            i += 1
            continue
        start, parts = i + 1, []
        while i < len(lines):
            line = lines[i]
            i += 1
            if line.lstrip().startswith("#") or (parts and not line.strip()):
                continue
            parts.append(re.sub(r"\\\s*$", "", line).strip())
            if not re.search(r"\\\s*$", line):
                break
        whole = " ".join(parts)
        word, _, rest = whole.partition(" ")
        for end in re.findall(r"<<-?\s*['\"]?(\w+)['\"]?", rest) if word.upper() in ("RUN", "COPY") else []:
            body = []
            while i < len(lines) and lines[i].strip() != end:
                body.append(lines[i].strip())
                i += 1
            i += 1
            rest += " ; " + " ; ".join(body) if word.upper() == "RUN" else ""
        out.append((start, word.upper(), rest.strip()))
    return out


def env_names(rest: str) -> list:
    pairs = re.findall(r"([\w.-]+)=(\"[^\"]*\"|'[^']*'|\S*)", rest)
    return pairs or ([tuple(rest.split(None, 1))] if len(rest.split(None, 1)) == 2 else [])


def audit_source(text: str) -> list:
    out, stages, user, user_line, copied = [], set(), None, 0, 0

    def add(rule, level, line, advice):
        out.append({"rule": rule, "level": level, "line": line, "advice": advice})

    last_from = 0
    for n, word, rest in instructions(text):
        if word == "FROM":
            words = [w for w in rest.split() if not w.startswith("--")]
            image = words[0] if words else ""
            tag = image.rsplit("/", 1)[-1]
            if image.lower() not in stages and image != "scratch" and "$" not in image and "@" not in image \
                    and (":" not in tag or tag.endswith(":latest")):
                add("unversioned-base", "warn", n, f"{image} can change on any build: name a version")
            user, user_line, copied, last_from = (image.lower() if image.lower() in stages else None), 0, 0, n
            if user:                                   # built on an earlier stage: its user carries over
                user = "inherited"
            if len(words) >= 3 and words[1].upper() == "AS":
                stages.add(words[2].lower())
        elif word == "USER":
            user, user_line = rest.split(":")[0].strip(), n
        elif word == "ARG":
            name = rest.split("=")[0].strip()
            if SECRET.search(name) and not NOT_SECRET.search(name):
                add("secret-in-image", "error", n, f"ARG {name} stays in the image history: use RUN --mount=type=secret")
        elif word == "ENV":
            for name, value in env_names(rest):
                if SECRET.search(name) and not NOT_SECRET.search(name) and value.strip("\"'"):
                    add("secret-in-image", "error", n, f"ENV {name} stays in the image: set it when the container starts")
        elif word in ("COPY", "ADD"):
            if "--from" not in rest and re.match(r"(?:--\S+\s+)*\.\/?\s", rest + " "):
                copied = copied or n
            if re.search(r"(?:^|[\s/\"])(?:\.env(?:\.\w+)?|id_rsa|[\w.-]+\.(?:pem|key))(?=[\s\",]|$)", rest):
                add("secret-in-image", "error", n, "copies a secret file into the image")
            if word == "ADD" and not re.search(r"https?://|git@|\.(?:tar|tgz|zip|gz|xz|bz2)\b", rest):
                add("add-instead-of-copy", "info", n, "use COPY for plain files; ADD also unpacks and downloads")
        elif word == "RUN":
            if copied and INSTALL.search(rest):
                add("install-after-copy", "warn", copied, "the source is copied before the install, so every code "
                    "change reinstalls the dependencies: copy the lock file first")
                copied = 0
            cached = re.search(r"--mount=type=cache\S*(?:target|dst|destination)=/var/lib/apt", rest)
            if re.search(r"\bapt-get\s+(?:-\S+\s+)*install\b", rest) and not cached:
                if not re.search(r"\bapt-get\s+(?:-\S+\s+)*update\b", rest):
                    add("apt-without-update", "warn", n, "a cached, old package list may be used: update in the same RUN")
                if "/var/lib/apt/lists" not in rest:
                    add("apt-lists-kept", "info", n, "end with rm -rf /var/lib/apt/lists/* to keep the layer small")
        elif word in ("CMD", "ENTRYPOINT") and not rest.startswith("["):
            add("shell-form", "warn", n, f'{word} as text runs through a shell, so the app may not get the stop signal: '
                f'use {word} ["program", "argument"]')
    if last_from and (user is None or user in ("root", "0")):
        add("runs-as-root", "warn", user_line or last_from, "the final image runs as root unless the base image sets "
            "a user: add USER")
    return sorted(out, key=lambda f: f["line"])


def docker_files(target: Path) -> list:
    if target.is_file():
        return [target]
    return sorted(p for p in target.rglob("*") if p.is_file() and NAME.search(p.name)
                  and not p.name.endswith(".dockerignore")
                  and not SKIP_DIRS & set(p.relative_to(target).parts[:-1]))


def has_ignore(path: Path, top: Path) -> bool:
    """A .dockerignore beside the file, in a parent up to `top`, or <name>.dockerignore."""
    folders = [f for f in [path.parent, *path.parent.parents] if f == top or top in f.parents] or [path.parent]
    return path.with_name(path.name + ".dockerignore").is_file() or any((f / ".dockerignore").is_file() for f in folders)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", type=Path, help="a project folder or one Dockerfile")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", choices=["warn", "error"], help="exit 1 when something this serious is found")
    args = ap.parse_args(argv)
    files = docker_files(args.path) if args.path.exists() else []
    if not files:
        print(f"no Dockerfile found: {args.path}", file=sys.stderr)
        return 2
    found, top = [], (args.path if args.path.is_dir() else args.path.parent).resolve()
    for p in files:
        text = p.read_text(encoding="utf-8", errors="replace")
        rows = audit_source(text)
        if re.search(r"(?im)^\s*(?:COPY|ADD)\s+(?!--from)", text) and not has_ignore(p.resolve(), top):
            rows.insert(0, {"rule": "no-dockerignore", "level": "warn", "line": 1,
                            "advice": "no .dockerignore: .git, .env and dependencies can end up in the image"})
        found += [dict(f, file=p.as_posix()) for f in rows]
    if args.json:
        print(json.dumps({"files": len(files), "findings": found}, indent=2))
    else:
        for f in found:
            print(f"{f['level']:<5} {f['file']}:{f['line']}  {f['rule']}: {f['advice']}")
        print(f"{len(files)} file(s), {len(found)} finding(s)")
    return int(bool(args.fail_on) and any(LEVELS.index(f["level"]) >= LEVELS.index(args.fail_on) for f in found))


if __name__ == "__main__":
    sys.exit(main())
