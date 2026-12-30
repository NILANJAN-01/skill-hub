#!/usr/bin/env python3
"""Audit Android app source for manifest, coroutine, Compose and ViewModel mistakes.

    python android_audit.py .                  # a project or one module
    python android_audit.py . --json
    python android_audit.py . --fail-on error  # for CI; also: warn

It reads source files only: nothing is built and no SDK is needed. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

LEVELS = ["info", "warn", "error"]
SKIP_DIRS = {"build", ".gradle", ".git", ".idea", "node_modules", "out"}
A = "{http://schemas.android.com/apk/res/android}"
COMPONENTS = ("activity", "activity-alias", "service", "receiver", "provider")
# A library or the platform checks the caller for these, so a missing android:permission is expected.
CHECKED_ELSEWHERE = {"androidx.car.app.CarAppService", "android.media.browse.MediaBrowserService",
                     "androidx.media3.session.MediaSessionService", "androidx.media3.session.MediaLibraryService",
                     "android.appwidget.action.APPWIDGET_UPDATE", "android.intent.action.MEDIA_BUTTON"}
TOKENS = re.compile(r'//[^\n]*|/\*.*?\*/|"""(.*?)"""|"((?:\\.|[^"\\\n])*)"|\'(?:\\.|[^\'\\\n])\'', re.S)
TEST_DIR = re.compile(r"^(?:test|androidTest|testFixtures|sharedTest)|Test$|^test[A-Z]")


def blank(text: str) -> str:
    """The code with comments and string contents replaced by spaces, so positions and lines stay the same."""
    return TOKENS.sub(lambda m: re.sub(r"[^\n]", " ", m.group()), text)


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def audit_manifest(text: str) -> list:
    out = []

    def add(rule, level, needle, advice):
        out.append({"rule": rule, "level": level, "line": line_of(text, max(text.find(needle), 0)), "advice": advice})

    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return [{"rule": "bad-xml", "level": "error", "line": e.position[0], "advice": f"the manifest is not valid XML: {e}"}]
    app = root.find("application")
    if app is None:
        return out
    if app.get(A + "debuggable") == "true":
        add("debuggable", "error", "android:debuggable", "remove it: the build type sets this, and a release must not be debuggable")
    if app.get(A + "usesCleartextTraffic") == "true":
        add("cleartext", "warn", "android:usesCleartextTraffic", "allows plain HTTP everywhere: use a network security "
            "config that names the exact hosts, for debug builds only")
    for kind in COMPONENTS:
        for c in app.findall(kind):
            name, exported = c.get(A + "name", "?"), c.get(A + "exported")
            needle = f'"{name}"'
            filters = c.findall("intent-filter")
            actions = {a.get(A + "name") for f in filters for a in f.findall("action")}
            if filters and exported is None and kind != "provider":
                add("exported-missing", "error", needle, f"{name} has an intent filter but no android:exported: apps that "
                    "target Android 12 or higher fail to install")
            guarded = any(c.get(A + p) for p in ("permission", "readPermission", "writePermission"))
            if exported == "true" and kind in ("service", "receiver", "provider") and not guarded \
                    and not actions & CHECKED_ELSEWHERE:
                add("exported-unprotected", "warn", needle, f"any app can call {name}: set exported to false, or require a "
                    "permission, or check the caller in code")
    return out


def view_models(code: str) -> list:
    """[(start, end)] of classes that extend ViewModel."""
    out = []
    for m in re.finditer(r"\bclass\s+\w+[^{;]*?:\s*(?:\w+,\s*)*(?:Android)?ViewModel\s*\(", code):
        start = code.find("{", m.end())
        depth, end = 0, len(code)
        for i in range(start, len(code)) if start >= 0 else ():
            depth += {"{": 1, "}": -1}.get(code[i], 0)
            if depth == 0:
                end = i
                break
        out.append((m.start(), end))
    return out


def audit_kotlin(text: str, test: bool = False) -> list:
    code, out = blank(text), []

    def find(pattern, rule, level, advice, where=None, flags=0):
        for m in re.finditer(pattern, code, flags):
            if where is None or any(a <= m.start() < b for a, b in where):
                out.append({"rule": rule, "level": level, "line": line_of(code, m.start()), "advice": advice})

    if test:
        find(r"\bThread\.sleep\s*\(", "sleep-in-test", "warn", "slow and flaky: wait for a condition, or use runTest and virtual time")
        return out
    find(r"\bGlobalScope\s*\.\s*(?:launch|async)\b", "global-scope", "warn",
         "nothing cancels this work: use viewModelScope, lifecycleScope or an injected application scope")
    find(r"\brunBlocking\s*(?:<[^>]*>\s*)?[({]", "run-blocking", "warn",
         "blocks the calling thread, and freezes the app on the main thread: make the caller suspend")
    if "androidx.glance" not in code:                      # app widgets have no such lifecycle
        find(r"\.collectAsState\s*\(", "collect-not-lifecycle-aware", "warn",
             "keeps collecting while the app is in the background: use collectAsStateWithLifecycle")
    models = view_models(code)
    find(r"\bAndroidViewModel\s*\(", "android-view-model", "info",
         "Google advises against AndroidViewModel: move the work that needs a Context to the data layer")
    find(r"^[ \t]*(?:public[ \t]+)?va[lr][ \t]+\w+[ \t]*(?::[ \t]*Mutable(?:State|Shared)Flow\b|=[ \t]*Mutable(?:State|Shared)Flow\b)",
         "mutable-state-exposed", "warn", "any screen can change this state: keep it private and expose a StateFlow", models, re.M)
    for a, b in models:
        head = code[a:code.find("{", a) if code.find("{", a) >= 0 else b]
        m = re.search(r":\s*(Context|Activity|Resources|View|Fragment|NavController)\b", head)
        if m and "@ApplicationContext" in head:            # does not leak, but still hard to test
            out.append({"rule": "view-model-needs-context", "level": "info", "line": line_of(code, a + m.start()),
                        "advice": "Google advises to keep Context out of a ViewModel: move this work to the data layer"})
        elif m:
            out.append({"rule": "view-model-holds-ui", "level": "warn", "line": line_of(code, a + m.start()),
                        "advice": f"a ViewModel outlives the screen, so holding {m.group(1)} can leak it"})
    for m in re.finditer(r"\bLog\.[vdiwe]\s*\(|\bTimber\.[vdiwe]\s*\(", code):
        call = text[m.start():text.find("\n", m.start()) if "\n" in text[m.start():] else None]
        if re.search(r"(?i)\$\{?\w*(?:password|token|secret|apikey)\w*|[,+]\s*\w*(?:password|token|secret|apikey)\w*\s*\)", call):
            out.append({"rule": "secret-in-log", "level": "error", "line": line_of(code, m.start()),
                        "advice": "logs can be read from a bug report: never log passwords or tokens"})
    return sorted(out, key=lambda f: f["line"])


def source_files(target: Path) -> list:
    if target.is_file():
        return [target]
    out = []
    for folder, subdirs, files in os.walk(target):
        subdirs[:] = sorted(d for d in subdirs if d not in SKIP_DIRS)
        out += [Path(folder) / f for f in sorted(files) if f == "AndroidManifest.xml" or f.endswith(".kt")]
    return out


def is_test(path: Path) -> bool:
    parts = path.parts
    return any(a == "src" and TEST_DIR.search(b) for a, b in zip(parts, parts[1:]))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", type=Path, help="a project folder, a Kotlin file or an AndroidManifest.xml")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", choices=["warn", "error"], help="exit 1 when something this serious is found")
    args = ap.parse_args(argv)
    files = source_files(args.path) if args.path.exists() else []
    if not files:
        print(f"no Kotlin file or AndroidManifest.xml found: {args.path}", file=sys.stderr)
        return 2
    found = []
    for p in files:
        text = p.read_text(encoding="utf-8-sig", errors="replace")
        if p.suffix == ".kt":
            rows = audit_kotlin(text, is_test(p))
        else:
            rows = [] if is_test(p) else audit_manifest(text)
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
