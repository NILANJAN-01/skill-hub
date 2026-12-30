#!/usr/bin/env python3
"""Audit the manifests and code of an Android Automotive OS (AAOS) app against Google's rules for its category.

    python aaos_audit.py .                            # every car manifest in a project
    python aaos_audit.py path/to/merged/AndroidManifest.xml --category media
    python aaos_audit.py . --fail-on error            # for CI; also: warn; --json for tools

Source manifests miss what libraries add: check the merged manifest too. Standard library only.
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
CAR = "android.hardware.type.automotive"
CAR_ACTIVITY = "androidx.car.app.activity.CarAppActivity"
# Cars may lack these. Each can also be required without a uses-feature: by a permission or by a fixed orientation.
OPTIONAL = {"android.hardware.wifi": r"permission\.(?:ACCESS|CHANGE)_WIFI_(?:STATE|MULTICAST_STATE)\"",
            "android.hardware.camera": r"permission\.CAMERA\"",
            "android.hardware.screen.portrait": r"screenOrientation=\"\w*[pP]ortrait\"",
            "android.hardware.screen.landscape": r"screenOrientation=\"\w*[lL]andscape\""}
CATEGORIES = ("media", "template", "parked")


def line_of(text: str, needle: str) -> int:
    return text.count("\n", 0, max(text.find(needle), 0)) + 1


def is_car_manifest(root) -> bool:
    return any(f.get(A + "name") == CAR for f in root.findall("uses-feature")) or \
        any(m.get(A + "name") == "com.android.automotive" for m in root.findall("application/meta-data")) or \
        any(p.get(A + "name", "").startswith("android.car.permission.") for p in root.findall("uses-permission"))


def category_of(root, desc: str = "") -> str:
    """media, template or parked; "" when the manifest does not tell."""
    uses = set(re.findall(r"<uses\s+name=\"(\w+)\"", desc))
    app = root.find("application")
    activities = {a.get(A + "name") for a in root.findall("application/activity")}
    if "template" in uses or CAR_ACTIVITY in activities:
        return "template"
    if "media" in uses:
        return "media"
    return "parked" if app is not None and app.get(A + "appCategory") in ("video", "game") else ""


def audit_manifest(text: str, category: str = "", desc: str = "") -> list:
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return [{"rule": "bad-xml", "level": "error", "line": e.position[0], "advice": f"the manifest is not valid XML: {e}"}]
    category, out = category or category_of(root, desc), []

    def add(rule, level, needle, advice):
        out.append({"rule": rule, "level": level, "line": line_of(text, needle), "advice": advice})

    features = {f.get(A + "name"): f.get(A + "required") for f in root.findall("uses-feature")}
    app = root.find("application")
    metas = {m.get(A + "name") for m in root.findall("application/meta-data")}
    activities = root.findall("application/activity")
    if not category:
        add("unknown-category", "info", "<application", "cannot tell the app's category: run again with --category")
    if CAR not in features:
        add("car-feature-missing", "error", "<manifest", f"declare <uses-feature android:name=\"{CAR}\">")
    elif category in ("media", "template") and features[CAR] == "false":
        add("car-feature-optional", "error", CAR, "media and templated apps need android:required=\"true\" for this feature")
    for name, implied in OPTIONAL.items():
        by = re.search(implied, text)
        if name in features and features[name] != "false":
            add("play-feature-required", "error", name, f"not every car has {name}, so Google Play hides the app there: "
                "set android:required=\"false\"")
        elif name not in features and by:
            add("play-feature-implied", "warn", by.group(), f"this makes {name} required, and not every car has it: "
                "declare the feature with android:required=\"false\"")
    if "com.google.android.gms.car.application" in metas and features.get(CAR) != "false":
        add("android-auto-metadata", "error", "com.google.android.gms.car.application",
            "this entry is for Android Auto: move it to the phone module")
    if category in ("media", "template") and "com.android.automotive" not in metas:
        add("automotive-desc-missing", "error", "<application", "add the com.android.automotive meta-data that points to "
            "res/xml/automotive_app_desc.xml")
    for p in root.findall("uses-permission"):
        name = p.get(A + "name", "")
        if re.match(r"com\.google\.android\.gms\.permission\.CAR_", name):
            add("android-auto-permission", "warn", name, "works only on Android Auto: on AAOS use the android.car.permission name"
                if not name.endswith("MILEAGE") else "Play apps cannot read the odometer on AAOS")

    for act in activities:
        name = act.get(A + "name", "?")
        optimised = any(m.get(A + "name") == "distractionOptimized" and m.get(A + "value") == "true" for m in act.findall("meta-data"))
        launcher = any(c.get(A + "name") == "android.intent.category.LAUNCHER" for c in act.findall("intent-filter/category"))
        if name == CAR_ACTIVITY:
            want = {"exported": "true", "launchMode": "singleTask", "theme": "@android:style/Theme.DeviceDefault.NoActionBar"}
            for key, value in want.items():
                # A merged manifest holds launchMode as the number 2.
                if act.get(A + key) not in (value, "2" if key == "launchMode" else value):
                    add("car-activity-setup", "error", name, f"CarAppActivity needs android:{key}=\"{value}\"")
            if not optimised:
                add("car-activity-setup", "error", name, "CarAppActivity needs the distractionOptimized meta-data, or it is "
                    "blocked while driving")
        elif optimised:
            if category:
                add("distraction-optimised", "error", name, f"{name} must not be marked distractionOptimized in this kind of "
                    "app: Google rejects it, and it would stay on screen while driving")
            else:
                add("distraction-optimised", "warn", name, f"{name} stays on screen while driving: a person must confirm that it "
                    "follows the driver distraction guidelines")
        if category == "media" and launcher:
            add("media-launcher", "error", name, f"{name}: a media app has no launcher activity on AAOS, the system draws its screens")
    if category == "template":
        if not any(a.get(A + "name") == CAR_ACTIVITY for a in activities):
            add("car-activity-missing", "error", "<application", "declare androidx.car.app.activity.CarAppActivity "
                "(from androidx.car.app:app-automotive)")
        if not any(f.startswith("android.software.car.templates_host") for f in features if f):
            add("templates-host-missing", "error", "<manifest", "declare the feature android.software.car.templates_host")
    if category == "media" and app is not None and app.get(A + "appCategory") != "audio":
        add("media-category", "warn", "<application", "set android:appCategory=\"audio\"")
    return out


def audit_code(text: str) -> list:
    out, lines = [], [re.sub(r"//.*|^\s*\*.*", "", x) for x in text.splitlines()]
    for n, code in enumerate(lines, 1):
        debug_only = re.search(r"DEBUG", " ".join(lines[max(n - 4, 0):n]))
        if "ALLOW_ALL_HOSTS_VALIDATOR" in code and not debug_only and not code.lstrip().startswith("import"):
            out.append({"rule": "any-host-allowed", "level": "warn", "line": n, "advice": "any app can connect as the car host: "
                        "allow this in debug builds only, and use an allowlist in release"})
        if re.search(r"\b(?:CarDrivingStateManager|CAR_DRIVING_STATE_SERVICE)\b", code) and not code.lstrip().startswith("import"):
            out.append({"rule": "driving-state", "level": "info", "line": n, "advice": "a system API that normal apps cannot use: "
                        "listen to CarUxRestrictionsManager"})
    return out


def description_of(manifest: Path, top: Path, text: str) -> str:
    """automotive_app_desc.xml beside the manifest, or the only one in the project when a module shares it.
    Only for a manifest that points to it: in a repository with several apps it may belong to another one."""
    if "com.android.automotive" not in text:
        return ""
    near = manifest.parent / "res" / "xml" / "automotive_app_desc.xml"
    if near.is_file():
        return near.read_text(encoding="utf-8", errors="replace")
    if top.is_dir():
        shared = [f for f in walk(top) if f.name == "automotive_app_desc.xml"]
        if len(shared) == 1:
            return shared[0].read_text(encoding="utf-8", errors="replace")
    return ""


def walk(top: Path) -> list:
    out = []
    for folder, subdirs, files in os.walk(top):
        subdirs[:] = sorted(d for d in subdirs if d not in SKIP_DIRS)
        out += [Path(folder) / f for f in sorted(files)]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", type=Path, help="a project folder or one AndroidManifest.xml")
    ap.add_argument("--category", choices=CATEGORIES, default="", help="media, template (Car App Library) or parked "
                    "(video, game, browser); default: read from the project")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", choices=["warn", "error"], help="exit 1 when something this serious is found")
    args = ap.parse_args(argv)
    files = ([args.path] if args.path.is_file() else walk(args.path)) if args.path.exists() else []
    found, manifests = [], 0
    for p in files:
        text = p.read_text(encoding="utf-8-sig", errors="replace") if p.name.endswith((".xml", ".kt", ".java")) else ""
        if p.name.endswith("Manifest.xml") or p == args.path:
            try:
                car = p == args.path or is_car_manifest(ET.fromstring(text))
            except ET.ParseError:
                car = False
            if car:
                manifests += 1
                found += [dict(f, file=p.as_posix()) for f in audit_manifest(text, args.category, description_of(p, args.path, text))]
        elif text and p.suffix in (".kt", ".java"):
            found += [dict(f, file=p.as_posix()) for f in audit_code(text)]
    if not manifests:
        print(f"no manifest for Android Automotive OS found: {args.path}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"manifests": manifests, "findings": found}, indent=2))
    else:
        for f in found:
            print(f"{f['level']:<5} {f['file']}:{f['line']}  {f['rule']}: {f['advice']}")
        print(f"{manifests} car manifest(s), {len(found)} finding(s)")
    return int(bool(args.fail_on) and any(LEVELS.index(f["level"]) >= LEVELS.index(args.fail_on) for f in found))


if __name__ == "__main__":
    sys.exit(main())
