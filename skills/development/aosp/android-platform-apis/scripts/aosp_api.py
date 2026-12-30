#!/usr/bin/env python3
"""Look up Android and Car (AAOS) platform APIs in the API lists of the Android source.

    python aosp_api.py find PowerManager.reboot --android 14       # who may call it, which permission
    python aosp_api.py find CarPowerManager --android 16           # a class and its members
    python aosp_api.py compare CarWifiManager --android 13,14,15,16
    python aosp_api.py permission android.car.permission.CAR_SPEED --android 15
    python aosp_api.py source CarPropertyManager --android 15 --grep areaId

--android takes a version (14, 12L) or a branch of android.googlesource.com (android14-qpr3-release, main).
--tree DIR reads a local AOSP checkout instead. Downloads are kept for a week in the temp folder.
Standard library only (Python 3.8+). It only reads.
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOST = "https://android.googlesource.com/platform/"
KEEP_SECONDS = 7 * 24 * 3600
LEVELS = {"public": "any app", "system": "system apps only (@SystemApi)", "module": "Android's own modules only",
          "test": "tests only (@TestApi)"}
BASE, CAR = "frameworks/base", "packages/services/Car"
FILES = {"public": "current.txt", "system": "system-current.txt", "module": "module-lib-current.txt", "test": "test-current.txt"}
# (area, repository, folder of the API lists, levels in it, needed for a complete answer)
LISTS = [("car", CAR, "car-lib/api", ("public", "system"), True),
         ("android", BASE, "core/api", ("public", "system", "module", "test"), True),
         ("android", "packages/modules/Wifi", "framework/api", ("public", "system"), False),
         ("android", "packages/modules/Connectivity", "framework/api", ("public", "system"), False),
         ("android", "packages/modules/Connectivity", "framework-t/api", ("public", "system"), False),
         ("android", "packages/modules/Bluetooth", "framework/api", ("public", "system"), False)]
MANIFESTS = {"car": (CAR, "service/AndroidManifest.xml"), "android": (BASE, "core/res/AndroidManifest.xml")}
SOURCE_DIRS = {"car": [(CAR, "car-lib/src")],
               "android": [(BASE, d) for d in ("core/java", "media/java", "location/java", "telephony/java", "graphics/java",
                                               "services/core/java", "packages/SystemUI/src")]
               + [("packages/modules/Wifi", "framework/java"), ("packages/modules/Connectivity", "framework/src"),
                  ("packages/modules/Connectivity", "framework-t/src"), ("packages/modules/Bluetooth", "framework/java")]}
CLASS = re.compile(r"^  \S.*?\b(?:class|interface|enum|@interface)\s+([\w.]+)")
MEMBER = re.compile(r"^    (method|ctor|field|enum_constant)\s+(.*);")


class Unreachable(Exception):
    """The source could not be read for a reason other than "no such file"."""


def branch_of(android: str) -> str:
    if re.fullmatch(r"\d{2}L?", android):
        return f"android{android}-release"
    if not re.fullmatch(r"[\w][\w.-]*", android):
        raise ValueError(f"not an Android version or branch: {android}")
    return android


class Source:
    """Files of the Android source: from a local checkout, or from one branch on the web."""

    def __init__(self, branch: str, tree: Path = None, cache: Path = None):
        self.branch, self.tree = branch, tree
        self.cache = cache or Path(tempfile.gettempdir()) / "aosp-api-cache"

    def url(self, repo: str, path: str) -> str:
        return f"{HOST}{repo}/+/refs/heads/{self.branch}/{path}"

    def read(self, repo: str, path: str):
        """The text of a file, or None when it does not exist there."""
        if self.tree:
            f = self.tree / repo / path
            return f.read_text(encoding="utf-8", errors="replace") if f.is_file() else None
        kept = self.cache / self.branch / re.sub(r"[^\w.-]", "_", f"{repo}/{path}")
        if kept.is_file() and time.time() - kept.stat().st_mtime < KEEP_SECONDS:
            return kept.read_text(encoding="utf-8")
        try:
            with urllib.request.urlopen(self.url(repo, path) + "?format=TEXT", timeout=60) as r:
                text = base64.b64decode(r.read()).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise Unreachable(f"{self.url(repo, path)}: HTTP {e.code}")
        except OSError as e:
            raise Unreachable(f"{self.url(repo, path)}: {e}")
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_text(text, encoding="utf-8")
        return text


def parse(text: str, level: str, area: str) -> list:
    """One entry per class and per member of a signature file."""
    out, package, cls = [], "", ""
    for line in text.splitlines():
        if line.startswith("package "):
            package = re.search(r"([\w.]+)\s*\{", line).group(1)
            continue
        m = MEMBER.match(line)
        if m and cls:
            kind, body = m.groups()
            plain = re.sub(r"@[\w.]+(?:\((?:[^()\"]|\"[^\"]*\"|\([^()]*\))*\))?\s*", "", body)
            if kind == "field" or kind == "enum_constant":
                name = re.split(r"\s*=\s*", plain)[0].split()[-1]
            else:
                name = plain[:plain.find("(")].split()[-1].split(".")[-1]
            out.append({"kind": kind, "class": f"{package}.{cls}", "name": name, "text": body, "level": level, "area": area})
            continue
        m = CLASS.match(line)
        if m:
            cls = m.group(1)
            out.append({"kind": "class", "class": f"{package}.{cls}", "name": cls, "text": line.strip(" {"), "level": level,
                        "area": area})
    return out


def load(source: Source, area: str) -> tuple:
    """(entries, notes about lists that could not be found)."""
    jobs, notes = [], []
    for list_area, repo, folder, levels, needed in LISTS:
        if area in ("all", list_area):
            jobs += [(list_area, repo, folder, level, needed) for level in levels]

    def get(job):
        list_area, repo, folder, level, _ = job
        text = source.read(repo, f"{folder}/{FILES[level]}")
        if text is None and repo == BASE:                 # Android 11 and older
            text = source.read(repo, f"api/{FILES[level]}")
        return text

    entries = []
    with ThreadPoolExecutor(4) as pool:
        for job, text in zip(jobs, pool.map(get, jobs)):
            if text is not None:
                entries += parse(text, job[3], job[0])
            elif job[4] and job[3] in ("public", "system"):
                raise Unreachable(f"no API list {job[1]}/{job[2]}/{FILES[job[3]]} in {source.tree or source.branch}")
            elif job[3] == "public":
                notes.append(f"not in this version as a separate list: {job[1]}")
    return entries, notes


def search(entries: list, query: str) -> list:
    """Entries for a class, Class.member, Class#member, a full name or a bare member name."""
    q = query.replace("#", ".").strip(".").lower()
    classes = [e for e in entries if e["kind"] == "class" and ("." + e["class"].lower()).endswith("." + q)]
    if classes:
        names = {e["class"] for e in classes}
        return [e for e in entries if e["class"] in names]
    if "." in q:
        owner, member = q.rsplit(".", 1)
        return [e for e in entries if e["name"].lower() == member and ("." + e["class"].lower()).endswith("." + owner)
                and e["kind"] != "class"]
    return [e for e in entries if e["name"].lower() == q and e["kind"] != "class"]


def flags_of(text: str) -> list:
    out = ["deprecated"] if "@Deprecated" in text else []
    m = re.search(r'@FlaggedApi\("([^"]+)"\)', text)
    return out + ([f"behind flag {m.group(1)}"] if m else [])


def constants(entries: list) -> dict:
    out = {}
    for e in entries:
        m = re.search(r'=\s*"([^"]*)"', e["text"]) if e["kind"] == "field" else None
        if m:
            out[f"{e['class']}.{e['name']}"] = m.group(1)
    return out


def needs(text: str, known: dict) -> str:
    """The permissions in @RequiresPermission, with their real names."""
    m = re.search(r"@RequiresPermission\(((?:[^()\"]|\"[^\"]*\")*)\)", text)
    if not m:
        return ""
    body = m.group(1)
    names = [known.get(n, n) for n in re.findall(r"[A-Za-z_][\w]*(?:\.\w+)+", body)]
    return (" or " if "anyOf" in body else " and ").join(names) + (" (in some cases)" if "conditional=true" in body else "")


def shorten(text: str) -> str:
    text = re.sub(r"@(?:RequiresPermission|FlaggedApi)\((?:[^()\"]|\"[^\"]*\")*\)\s*", "", text)
    return re.sub(r"^public ", "", re.sub(r"@(?:NonNull|Nullable|Deprecated)\s+", "", text))


def permissions(text: str) -> dict:
    out = {}
    for m in re.finditer(r"<permission\s([^>]*)>", re.sub(r"<!--.*?-->", "", text, flags=re.S)):
        name = re.search(r'android:name="([^"]+)"', m.group(1))
        level = re.search(r'android:protectionLevel="([^"]+)"', m.group(1))
        if name:
            out[name.group(1)] = level.group(1) if level else "normal"
    return out


def who(level: str) -> str:
    base = level.split("|")[0]
    if base == "normal":
        return "any app that declares it"
    if base == "dangerous":
        return "any app that declares it, after the user agrees"
    extra = [w for w in level.split("|")[1:]]
    text = "apps signed with the platform key"
    if "privileged" in extra:
        text += ", and preinstalled apps in priv-app that are on the privileged permission allowlist"
    others = [w for w in extra if w != "privileged"]
    return text + (f"; also by the rules for: {', '.join(others)}" if others else "")


def all_permissions(source: Source, area: str) -> dict:
    out = {}
    for key, (repo, path) in MANIFESTS.items():
        if area in ("all", key):
            out.update(permissions(source.read(repo, path) or ""))
    return out


def area_of(query: str, area: str) -> str:
    """Read only the car lists when the name says so: they are small."""
    if area != "all":
        return area
    q = query.lower()
    return "car" if q.startswith(("android.car.", "car.")) or re.match(r"Car[A-Z]\w*(?:Manager|Info|State|Restrictions)", query) else "all"


def cmd_find(args, source) -> int:
    entries, notes = load(source, area_of(args.name, args.area))
    rows = search(entries, args.name)
    known = constants(entries)
    if not rows:
        print(f"{args.name}: in no API list of {source.tree or source.branch}. It does not exist in this version, or it is "
              "hidden (@hide). Check with: source <Class> --grep <name>")
        return 1
    levels = all_permissions(source, area_of(args.name, args.area)) if any("@RequiresPermission" in r["text"] for r in rows) else {}
    if args.json:
        print(json.dumps([dict(r, needs=needs(r["text"], known), flags=flags_of(r["text"])) for r in rows], indent=2))
        return 0
    seen, shown = None, 0
    first = {}
    for r in rows:
        first.setdefault(r["class"], r["level"])          # the public list is read first
    for r in sorted(rows, key=lambda r: (r["class"], r["kind"] != "class", list(LEVELS).index(r["level"]))):
        if r["class"] != seen:
            seen = r["class"]
            print(f"\n{seen}  [{first[seen]}: {LEVELS[first[seen]]}]" if r["kind"] == "class" else f"\n{seen}")
        if r["kind"] == "class":
            for f in flags_of(r["text"]) if r["level"] == first[seen] else []:
                print(f"    {f}")
            continue
        shown += 1
        if shown > args.limit:
            continue
        need = needs(r["text"], known)
        named = [n for n in re.findall(r"[\w.]+\.[\w.]+", need)]
        detail = [f"needs {need}" + "".join(f" [{levels[n]}]" for n in named if n in levels)] if need else []
        print(f"  {r['level']:<6} {shorten(r['text'])}")
        held = [levels[n].startswith("signature") for n in named if n in levels]
        if r["level"] == "public" and held and (all(held) if " or " in need else any(held)):
            detail.append("public, but normal apps cannot hold this permission")
        for d in detail + flags_of(r["text"]):
            print(f"         {d}")
    if shown > args.limit:
        print(f"\n... {shown - args.limit} more: use Class.member, or --limit")
    print(f"\nFrom the API lists of {source.tree or source.branch}. No permission shown does not mean that none is needed: read the "
          "documentation of the method.")
    for n in notes:
        print(n)
    return 0


def cmd_compare(args, source) -> int:
    found, code = [], 1
    for android in args.android.split(","):
        src = Source(branch_of(android.strip()), None, source.cache)
        try:
            entries, _ = load(src, area_of(args.name, args.area))
        except Unreachable as e:
            found.append((android, f"not read: {e}"))
            continue
        rows = search(entries, args.name)
        if not rows:
            found.append((android, "not in the API lists"))
            continue
        code = 0
        level = min((r["level"] for r in rows), key=list(LEVELS).index)
        members = len({r["text"] for r in rows if r["kind"] != "class"})
        heads = [r for r in rows if r["kind"] == "class"] or rows
        extra = sorted({f for r in heads for f in flags_of(r["text"])})
        found.append((android, f"{level}, {members} member(s)" + (f", {'; '.join(extra)}" if extra else "")))
    for android, text in found:
        print(f"{android:<24} {text}")
    return code


def cmd_permission(args, source) -> int:
    have = all_permissions(source, "car" if args.name.startswith("android.car.") else args.area)
    names = [n for n in have if n == args.name] or [n for n in have if args.name.lower() in n.lower()]
    for n in sorted(names)[:args.limit]:
        print(f"{n}\n    {have[n]}: {who(have[n])}")
    if not names:
        print(f"{args.name}: not declared by Android or the car service in {source.tree or source.branch}")
    return 0 if names else 1


def cmd_source(args, source) -> int:
    area = area_of(args.name, args.area)
    entries, _ = load(source, area)
    q = args.name.lower()
    names = sorted({e["class"] for e in entries if e["kind"] == "class" and ("." + e["class"].lower()).endswith("." + q)})
    if not names and args.name.count(".") > 1:
        names = [args.name]                                # a hidden class, given with its package
    if not names:
        print(f"{args.name}: not in the API lists. For a hidden class give the full name with its package, or search "
              f"https://cs.android.com/search?q=class:{args.name}")
        return 1
    code = 1
    for name in names[:5]:
        parts = name.split(".")
        top = next((i for i, p in enumerate(parts) if p[:1].isupper()), len(parts) - 1)
        rel = "/".join(parts[:top + 1]) + ".java"
        dirs = SOURCE_DIRS["car"] if name.startswith("android.car.") else SOURCE_DIRS["android"]
        for repo, folder in dirs:
            text = source.read(repo, f"{folder}/{rel}")
            if text is None:
                continue
            code = 0
            print(source.tree / repo / folder / rel if source.tree else source.url(repo, f"{folder}/{rel}"))
            lines = text.splitlines()
            hits = [i for i, x in enumerate(lines) if args.grep and args.grep.lower() in x.lower()]
            for i in hits[:args.limit]:
                print(f"  {i + 1}: {lines[i].strip()}")
            if args.grep:
                print(f"  {len(hits)} line(s) with {args.grep}")
            break
        else:
            print(f"{name}: source file not found where it usually is. Search https://cs.android.com/search?q=class:{parts[-1]}")
    return code


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, text in (("find", "a class, Class.member or member"), ("compare", "one name in several versions"),
                       ("permission", "who can hold a permission"), ("source", "where the code is")):
        p = sub.add_parser(name, help=text)
        p.add_argument("name")
        p.add_argument("--android", required=name == "compare", help="14, 12L, a branch such as main; compare: 13,14,15")
        p.add_argument("--area", choices=["all", "android", "car"], default="all")
        p.add_argument("--limit", type=int, default=40)
        if name != "compare":
            p.add_argument("--tree", type=Path, help="a local AOSP checkout")
        if name == "find":
            p.add_argument("--json", action="store_true")
        if name == "source":
            p.add_argument("--grep", help="show the lines with this text")
    args = ap.parse_args(argv)
    tree = getattr(args, "tree", None)
    if not args.android and not tree:
        ap.error("say which Android version the device has: --android 14 (adb shell getprop ro.build.version.release)")
    try:
        first = "local" if tree else branch_of(args.android.split(",")[0])
        source = Source(first, tree)
        return {"find": cmd_find, "compare": cmd_compare, "permission": cmd_permission, "source": cmd_source}[args.cmd](args, source)
    except (Unreachable, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
