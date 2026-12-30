#!/usr/bin/env python3
"""Route a user request to the right skills: split it into parts, grade each part, match installed skills.

    python route.py "request text" [--root DIR]... [--catalog catalog.json] [--json] [--top 3]
    python route.py --file request.txt

For every part of the request it prints a level (basic / advanced), the best matching installed skills with the
words that matched, missing inputs the skill will need (a file, a link, an image ...), missing tools, and a final
list of skills to load in order. Skills that are not installed but exist in a hub catalog are listed separately.
The project's stack (its test framework, language and CI, read from file names and manifests in the current
folder) decides between skills for different tools; --no-stack turns that off.

Standard library only (Python 3.8+). Read-only: it never installs, runs or writes anything.
"""

from __future__ import annotations

import argparse
import fnmatch
import importlib.util
import json
import math
import os
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HINTS_FILE = HERE.parent / "references" / "routing-hints.json"
STACKS_FILE = HERE.parent / "references" / "stacks.json"
EXAMPLES_FILE = HERE.parent / "references" / "example-requests.json"

PROJECT_DIRS = [".claude/skills", ".agents/skills", ".agent/skills", ".github/skills", ".cursor/skills",
                ".devin/skills", ".windsurf/skills", ".codex/skills", ".gemini/skills", ".opencode/skills",
                ".kilo/skills", ".roo/skills", ".cline/skills", ".junie/skills", ".kiro/skills"]
USER_DIRS = ["~/.claude/skills", "~/.agents/skills", "~/.gemini/config/skills", "~/.gemini/skills",
             "~/.copilot/skills", "~/.cursor/skills", "~/.config/devin/skills", "~/.codex/skills",
             "~/.config/opencode/skills", "~/.kilo/skills", "~/.roo/skills", "~/.cline/skills", "~/.junie/skills",
             "~/.kiro/skills"]

STOP = set("""a an and are as at be by can do for from has have how i in is it its me my of on or our so that the
their them then this to use used using want was we what when where which who will with you your please help make
need needs get give show tell about into out up any some many much more most less few than between until under over
after before above below again only just also even still if but not no yes ok okay should would could may might must
did does done am been being he she they there here now today tomorrow day days good better best thing things
something anything one two first second other another same such very really like think difference different know say
go going keep let us these those while because""".split())

ACTIONS = set("""analyse analyze check write create build make fix find explain review generate run test convert
tailor read summarise summarize compare improve optimise optimize debug add update refactor draft inspect extract
install plan report document translate""".split())

ADVANCED_WORDS = set("""end-to-end pipeline across multiple compare optimise optimize refactor migrate automate
architecture architectures coverage mutation benchmark regression integration whole entire every all""".split())

REQUIREMENTS = {
    "python": ("python", None), "adb": ("cmd", "adb"), "java": ("cmd", "java"), "jdk": ("cmd", "javac"),
    "gradle": ("cmd", "gradle"), "maven": ("cmd", "mvn"), "kotlinc": ("cmd", "kotlinc"),
    "ffmpeg": ("cmd", "ffmpeg"), "ffprobe": ("cmd", "ffprobe"), "docker": ("cmd", "docker"),
    "node": ("cmd", "node"), "npm": ("cmd", "npm"), "git": ("cmd", "git"), "tesseract": ("cmd", "tesseract"),
    "opencv": ("py", "cv2"), "pillow": ("py", "PIL"), "numpy": ("py", "numpy"),
}

# Words that appear in requests of every kind. They still add a little to a score, but never decide a match.
GENERIC = set("""add app application build bug change check code create data error every feature file files find fix
function good help issue line list look make name new number open page problem project read release remove review
run screen see set show start test tests text think time tool update user users version way work works
write wrong""".split())

# Folders that say nothing about the project's own stack.
STACK_SKIP = {"node_modules", "build", "dist", "out", "target", "venv", "vendor", "__pycache__", "fixtures",
              "site-packages", "skills"}
STACK_MAX_ENTRIES = 4000      # stop looking after this many files: the prompt hook must stay quick
STACK_MAX_DEPTH = 4

# What the prompt must contain for an input kind to count as "given".
INPUT_PATTERNS = {
    "url": (r"https?://\S+", "a link (http/https URL)"),
    "file": (r"[\w./\\:-]+\.[A-Za-z0-9]{1,6}\b|\battach|\bfile\b|\bpaste", "a file path, an attachment or pasted text"),
    "image": (r"\.(png|jpe?g|webp|gif|bmp|tiff?)\b|\bscreenshot|\bimage|\bphoto", "an image or screenshot"),
    "video": (r"\.(mp4|mov|mkv|webm|avi)\b|\bvideo|\brecording", "a video or screen recording"),
    "python-file": (r"\.py\b|\bpython\b", "a .py file"),
    "repo": (r"https?://\S+|\brepo|\brepository|\bproject|\bcodebase|\bfolder", "a repository path or URL"),
    "device": (r"\bdevice|\bphone|\bemulator|\badb\b|\bandroid", "a connected device or emulator"),
}


# ----------------------------------------------------------------------------- registry
def parse_frontmatter(text: str) -> dict:
    m = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*(?:\r?\n|$)", text, re.S)
    if not m:
        return {}
    out, parent = {}, None
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        kv = re.match(r"^\s*([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not kv:
            continue
        key, val = kv.group(1), kv.group(2).strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        if indent == 0:
            out[key], parent = ({}, key) if val == "" else (val, None)
        elif parent and isinstance(out.get(parent), dict):
            out[parent][key] = val
    return out


def roots_to_scan(extra: list, defaults: bool = True) -> list:
    roots = [Path(r).expanduser() for r in extra]
    if defaults:
        roots += [Path.cwd() / d for d in PROJECT_DIRS] + [Path(d).expanduser() for d in USER_DIRS]
        if (Path.cwd() / ".claude-plugin").is_dir():
            roots.append(Path.cwd() / "skills")
    return roots


def skill_folders(root: Path, depth: int = 3) -> list:
    """Folders under `root` that hold a SKILL.md: directly (an agent's skills folder) or nested up to
    `depth` levels (a hub clone: skills/<area>/<group>/<name>/)."""
    found = []
    try:
        children = sorted(p for p in root.iterdir() if p.is_dir())
    except OSError:
        return found
    for d in children:
        if d.name.startswith(".") or d.name == "__pycache__":
            continue
        if (d / "SKILL.md").is_file():
            found.append(d)
        elif depth > 1:
            found += skill_folders(d, depth - 1)
    return found


def scan(extra: list = (), defaults: bool = True) -> dict:
    reg = {}
    for root in roots_to_scan(list(extra), defaults):
        if not root.is_dir():
            continue
        for d in skill_folders(root):
            md = d / "SKILL.md"
            try:
                fm = parse_frontmatter(md.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                continue
            name = fm.get("name") or d.name
            if name not in reg:
                reg[name] = {"name": name, "description": fm.get("description", ""),
                             "compatibility": fm.get("compatibility", ""), "installed": True}
    return reg


def load_catalog(path: Path, installed: dict) -> dict:
    """Skills listed in a hub catalog.json that are not installed (so they can be suggested)."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {s["name"]: {"name": s["name"], "description": s.get("description", ""),
                        "compatibility": s.get("compatibility", ""), "installed": False}
            for s in data.get("skills", []) if s.get("name") and s["name"] not in installed}


def load_hints(path: Path = HINTS_FILE, examples: Path = EXAMPLES_FILE) -> dict:
    """Routing hints per skill, each with the hub's example requests for it under "examples"."""
    def read(file: Path) -> dict:
        try:
            return json.loads(file.read_text(encoding="utf-8")).get("skills", {})
        except (OSError, ValueError):
            return {}

    hints = read(path)
    for name, asks in read(examples).items():
        hints.setdefault(name, {})["examples"] = asks
    return hints


# ----------------------------------------------------------------------------- the project's stack
def load_stacks(path: Path = STACKS_FILE) -> dict:
    """{"stacks": {name: rules}, "gated": {skill: [stack names it needs]}}; empty when the file is missing."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    return {"stacks": data.get("stacks", {}), "gated": data.get("gated", {})}


def project_files(root: Path) -> list:
    """Files of the project, nearest first, limited in depth and number."""
    out, base = [], len(root.parts)
    for folder, subdirs, files in os.walk(root):
        depth = len(Path(folder).parts) - base
        subdirs[:] = [] if depth >= STACK_MAX_DEPTH else sorted(
            d for d in subdirs if d not in STACK_SKIP and not d.startswith("."))
        out += [Path(folder) / f for f in sorted(files)]
        if len(out) >= STACK_MAX_ENTRIES:
            break
    return out[:STACK_MAX_ENTRIES]


def is_hub_installer(path: Path) -> bool:
    """A downloaded skill-hub install.py: it is not part of the project, so it must not make it a Python one."""
    try:
        return path.name == "install.py" and "skill-hub.json" in path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False


def detect_stack(root: Path, stacks: dict = None) -> set:
    """Names of the stacks this project uses, from file names and a few manifests."""
    rules = (stacks or load_stacks())["stacks"]
    by_name = {}
    for path in project_files(root):
        if not is_hub_installer(path):
            by_name.setdefault(path.name, path)
    texts, found = {}, set()

    def text_of(name: str) -> str:
        if name not in texts:
            try:
                texts[name] = by_name[name].read_text(encoding="utf-8", errors="replace")[:200000].lower()
            except OSError:
                texts[name] = ""
        return texts[name]

    for stack, rule in rules.items():
        if any(fnmatch.filter(by_name, pattern) for pattern in rule.get("files", [])):
            found.add(stack)
            continue
        if any(next(root.glob(pattern), None) for pattern in rule.get("paths", [])):
            found.add(stack)
            continue
        for pattern, needle in rule.get("contains", {}).items():
            if any(needle.lower() in text_of(name) for name in fnmatch.filter(by_name, pattern)):
                found.add(stack)
                break
    return found


def named_stacks(text: str, stacks: dict) -> set:
    """Stacks the request itself names."""
    low = text.lower()
    return {name for name, rule in stacks["stacks"].items()
            if any(re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", low) if w[0].isalnum() else w in low
                   for w in rule.get("words", []))}


# ----------------------------------------------------------------------------- understanding the request
def tokens(text: str) -> list:
    return [t for t in re.findall(r"[a-z][a-z0-9+#-]*", text.lower()) if t not in STOP and len(t) > 1]


def stem(t: str) -> str:
    """Crude stem, so 'rebase', 'rebases' and 'rebasing' all become 'rebas'."""
    for suf in ("ing", "es", "s", "ed"):
        if t.endswith(suf) and len(t) - len(suf) >= 3:
            t = t[: -len(suf)]
            break
    if len(t) > 3 and t.endswith("e"):
        t = t[:-1]
    return t


def split_request(text: str) -> list:
    """Split a prompt into separate asks: lines, bullets, sentences, 'then', ';' and 'and <action>'."""
    text = re.sub(r"https?://\S+", lambda m: m.group(0).replace(".", "․"), text)   # keep URLs whole
    parts = re.split(r"\n+|(?<=[.!?])\s+|;\s*|\s+(?:and then|and also|after that|afterwards|then|also|plus)\s+", text)
    out = []
    for p in parts:
        p = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*", "", p).strip(" ,")
        if not p:
            continue
        sub = re.split(r"\s+and\s+(?=(?:" + "|".join(sorted(ACTIONS)) + r")\b)", p, flags=re.I)
        out += [s.strip(" ,") for s in sub if s.strip(" ,")]
    return [p.replace("․", ".") for p in out]


def level_of(part: str, n_matches: int = 1) -> str:
    words = re.findall(r"[a-z-]+", part.lower())
    if len(words) > 25 or any(w in ADVANCED_WORDS for w in words) or n_matches > 1:
        return "advanced"
    return "basic"


def missing_inputs(part: str, whole: str, needs: list) -> list:
    out = []
    for kind in needs:
        pat = INPUT_PATTERNS.get(kind)
        if pat and not re.search(pat[0], part + " " + whole, re.I):
            out.append(pat[1])
    return out


# ----------------------------------------------------------------------------- matching
# Test tools that rule each other out: naming one means the others are not meant.
FRAMEWORKS = ("playwright", "cypress", "robotframework", "pytest", "junit", "uiautomator")


def match(part: str, reg: dict, hints: dict, top: int = 3, context: str = "", stack: set = frozenset(),
          stacks: dict = None) -> list:
    """Rank skills: term overlap with name (x3), description (x1), routing hints (x2) and the words of the hub's example
    requests (x0.5); rare terms count more.
    Words that appear only in the surrounding request (context) count at 30%, so 'write tests for it' follows
    'this python file'.

    A skill tied to a tool (stacks.json, "gated") keeps its rank only when the request names the tool or the project
    uses it. A skill with "requires" hints needs one of those words. Otherwise its confidence is low. Words in
    GENERIC never make a match confident on their own."""
    stacks = stacks or load_stacks()
    named = named_stacks(part + " " + context, stacks)
    generic = {stem(w) for w in GENERIC}
    q = list(dict.fromkeys(stem(t) for t in tokens(part)))
    ctx = [t for t in dict.fromkeys(stem(t) for t in tokens(context)) if t not in q]
    low = part.lower()
    if not q or not reg:
        return []
    docs = {}
    for name, s in reg.items():
        hint_words = " ".join(hints.get(name, {}).get("keywords", []))
        docs[name] = ({stem(t) for t in tokens(name.replace("-", " "))},
                      {stem(t) for t in tokens(s["description"])},
                      {stem(t) for t in tokens(hint_words)},
                      {stem(t) for t in tokens(" ".join(hints.get(name, {}).get("examples", [])))})
    n = len(docs)
    scored = []

    def in_names(t: str, names: set) -> bool:
        """'linter' also finds the skill named lint-checker."""
        return t in names or (len(t) >= 5 and any(len(w) >= 4 and t.startswith(w) for w in names))

    def weight(t: str, name: str) -> float:
        nt, dt, ht, et = docs[name]
        known = (3.0 if in_names(t, nt) else 0) + (1.0 if t in dt else 0) + (2.0 if t in ht else 0)
        return known or (0.5 if t in et else 0)

    def rarity(t: str) -> float:
        df = sum(1 for words in docs.values() if any(t in w for w in words)) or 1
        return math.log((n + 1) / (df + 0.5)) * (0.4 if t in generic else 1)

    rare = {t: rarity(t) for t in q + ctx}
    for name, (nt, _, _, _) in docs.items():
        score, why = 0.0, []
        for t in q:
            w = weight(t, name)
            if w:
                score += w * rare[t]
                why.append(t)
        score += sum(0.3 * weight(t, name) * rare[t] for t in ctx)
        for phrase in hints.get(name, {}).get("phrases", []):
            if phrase.lower() in low:
                score += 6.0
                why.append(f'"{phrase}"')
        fits, in_stack, is_named, hint = True, False, False, hints.get(name, {})
        if hint.get("requires") and not any(re.search(r"(?<![a-z0-9])" + re.escape(w), low + " " + context.lower())
                                            for w in hint["requires"]):
            fits = False
        gate = set(stacks["gated"].get(name, []))
        if gate & named:
            is_named = True                          # the request names the tool
        elif gate and not named & set(FRAMEWORKS) and gate & set(stack):
            in_stack = True
            score *= 2.0                             # the project uses it, and no rival is named
        elif gate:
            fits = False
        if not fits:
            score *= 0.4
        if score > 0:
            scored.append({"skill": name, "score": round(score, 2), "matched": why,
                           "installed": reg[name]["installed"], "fits": fits, "in_stack": in_stack, "is_named": is_named,
                           "in_name": sum(1 for t in q if in_names(t, nt))})
    scored.sort(key=lambda r: (not r["fits"], -r["score"], r["skill"]))
    if scored:
        best = scored[0]["score"]
        floor = 1.2 * math.log(n + 1)                # rare words score higher in a big registry, so the bar rises too
        for r in scored:
            telling = [m for m in r["matched"] if m not in generic]
            phrase = any(m.startswith('"') for m in telling)
            # one bare word, or only words that fit any request, is weak evidence
            words_enough = len(r["matched"]) >= 2 and (bool(telling) or r["in_name"] >= 2 or r["in_stack"])
            strong = r["fits"] and (phrase or (r["is_named"] and bool(telling))
                                    or (words_enough and r["score"] >= floor * (0.5 if r["in_stack"] else 1)))
            if r["score"] >= max(8.0, 0.7 * best) and r is scored[0]:
                r["confidence"] = "high" if strong else "low"
            else:
                r["confidence"] = "medium" if r["score"] >= 0.5 * best and strong else "low"
    for r in scored:
        del r["fits"], r["in_name"], r["in_stack"], r["is_named"]
    return scored[:top]


def requirements_of(compat: str) -> list:
    low = compat.lower()
    found = [k for k in REQUIREMENTS if re.search(r"(?<![a-z])" + re.escape(k) + r"(?![a-z])", low)]
    if re.search(r"python\s*3", low) and "python" not in found:
        found.append("python")
    return found


def have(req: str) -> bool:
    kind, target = REQUIREMENTS[req]
    if kind == "python":
        return sys.version_info >= (3, 8)
    if kind == "cmd":
        return shutil.which(target) is not None
    try:
        return importlib.util.find_spec(target) is not None
    except (ImportError, ValueError):
        return False


# ----------------------------------------------------------------------------- routing
def route(text: str, reg: dict, hints: dict, top: int = 3, stack: set = frozenset()) -> dict:
    stacks = load_stacks()
    installed = {k: v for k, v in reg.items() if v["installed"]}
    parts = []
    for p in split_request(text):
        cands = match(p, reg, hints, top, text, stack, stacks)
        inst = [c for c in cands if c["installed"]]
        pick = inst[0] if inst and inst[0]["score"] >= 0.5 * cands[0]["score"] else None
        suggest = [c for c in cands if not c["installed"]][:1]
        needs = hints.get(pick["skill"], {}).get("needs", []) if pick else []
        tools = []
        if pick:
            tools = [r for r in requirements_of(installed[pick["skill"]]["compatibility"]) if not have(r)]
        parts.append({"part": p, "level": level_of(p, len(inst) if len(inst) > 1 and inst[1]["score"] > 0.8 * inst[0]["score"] else 1),
                      "skill": pick["skill"] if pick else None, "confidence": pick["confidence"] if pick else None,
                      "matched": pick["matched"] if pick else [], "alternatives": [c["skill"] for c in inst[1:] if c["confidence"] != "low"],
                      "not_installed_suggestion": suggest[0]["skill"] if suggest else None,
                      "missing_inputs": missing_inputs(p, text, needs) if pick else [], "missing_tools": tools})
    order = list(dict.fromkeys(p["skill"] for p in parts if p["skill"]))
    return {"request": text, "stack": sorted(stack), "parts": parts, "load": order,
            "chain": len(order) > 1, "unmatched": [p["part"] for p in parts if not p["skill"]]}


def render(r: dict) -> str:
    lines = [f"Request: {r['request']}"] + ([f"Project uses: {', '.join(r['stack'])}"] if r.get("stack") else [])
    lines += [f"Parts: {len(r['parts'])}", ""]
    for i, p in enumerate(r["parts"], 1):
        lines.append(f"{i}. [{p['level']}] {p['part']}")
        if p["skill"]:
            lines.append(f"     skill: {p['skill']} ({p['confidence']} confidence; matched: {', '.join(p['matched'])})")
            if p["confidence"] == "low":
                lines.append("     LOW CONFIDENCE: read the skill's description and confirm with the user before loading")
            if p["alternatives"]:
                lines.append(f"     also consider: {', '.join(p['alternatives'])}")
            if p["missing_inputs"]:
                lines.append("     ASK THE USER FOR: " + "; ".join(p["missing_inputs"]))
            if p["missing_tools"]:
                lines.append("     missing tools: " + ", ".join(p["missing_tools"]))
        else:
            lines.append("     skill: none installed matches")
            if p["not_installed_suggestion"]:
                lines.append(f"     in the hub but not installed: {p['not_installed_suggestion']} (offer to install)")
    lines.append("")
    if r["load"]:
        lines.append("Load, in order: " + " -> ".join(r["load"]))
        if r["chain"]:
            lines.append("Several skills are needed: plan the hand-offs with the skill-orchestrator skill if installed.")
    else:
        lines.append("No installed skill fits. Answer directly, or use find-skills to search the hub.")
    if r["unmatched"]:
        lines.append("Handle directly (no skill): " + "; ".join(r["unmatched"]))
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("request", nargs="?", help="the user's request text")
    ap.add_argument("--file", type=Path, help="read the request from a file instead")
    ap.add_argument("--root", action="append", default=[], help="extra skills folder to scan (repeatable)")
    ap.add_argument("--no-default-roots", action="store_true", help="scan only the --root folders")
    ap.add_argument("--catalog", type=Path, help="hub catalog.json: also suggest skills that are not installed")
    ap.add_argument("--no-stack", action="store_true", help="do not look at the project's files")
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    text = args.file.read_text(encoding="utf-8") if args.file else (args.request or "")
    if not text.strip():
        sys.exit("Give the request text, or --file FILE")
    reg = scan(args.root, not args.no_default_roots)
    catalog = args.catalog or (Path.cwd() / "catalog.json" if (Path.cwd() / "catalog.json").is_file() else None)
    if catalog:
        reg.update(load_catalog(catalog, reg))
    result = route(text, reg, load_hints(), args.top, set() if args.no_stack else detect_stack(Path.cwd()))
    print(json.dumps(result, indent=2) if args.json else render(result))


if __name__ == "__main__":
    main()
