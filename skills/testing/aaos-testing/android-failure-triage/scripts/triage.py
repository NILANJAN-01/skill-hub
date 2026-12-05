#!/usr/bin/env python3
"""Triage a failed Android build or test run, and measure what triage costs.

    python triage.py run build.log logcat.txt app/build/test-results --out triage-report
    python triage.py run bugreport.zip --package com.example.app
    python triage.py pilot add --case BUG-12 --manual-minutes 45 --assisted-minutes 12 --correct yes
    python triage.py pilot report

`run` sorts the inputs into Gradle build logs, JUnit XML results and logcat, runs the analyzer of the
matching skill on each, and writes TRIAGE.md (ranked findings and a bug ticket draft) and triage.json.
Exit code: 0 nothing found, 1 findings reported, 2 nothing could be analysed.

Needs the android-logcat-analyzer, gradle-android and junit-run-reports skills next to this one for the
input kinds they cover. Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
import statistics
import subprocess
import sys
import zipfile
from pathlib import Path

ANALYZERS = {
    "gradle": ("gradle-android", "gradle_doctor.py"),
    "junit": ("junit-run-reports", "junit_report.py"),
    "logcat": ("android-logcat-analyzer", "logcat_analyzer.py"),
}
GRADLE_RE = re.compile(r"^(FAILURE: Build failed|BUILD FAILED|\* What went wrong:|> Task :)", re.M)
LOGCAT_RE = re.compile(r"^(\d\d-\d\d \d\d:\d\d:\d\d\.\d{3}\s+(\d+\s+\d+\s+)?[VDIWEF][ /]|[VDIWEF]/[^(\n]+\(\s*\d+\):)", re.M)
SECRETS = [
    (re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._~+/=-]{12,}"), r"\1 [redacted]"),
    (re.compile(r"(?i)\b(token|password|passwd|secret|api[_-]?key)(\s*[=:]\s*)[^\s,;&\"']{4,}"), r"\1\2[redacted]"),
    (re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\.?\w\b(?<!\.kt)(?<!\.java)"), "[email]"),
    (re.compile(r"\beyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]{5,}\b"), "[jwt]"),
]
PILOT_FIELDS = ["case", "manual_minutes", "assisted_minutes", "correct", "note", "manual_tokens", "assisted_tokens"]
MIN_CASES = 10


def redact(text: str | None) -> str:
    """Mask obvious secrets and addresses before text goes into a report that gets shared."""
    text = text or ""
    for pattern, replacement in SECRETS:
        text = pattern.sub(replacement, text)
    return text


def read_head(path: Path, limit: int = 5_000_000) -> str:
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
            return fh.read(limit)
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read(limit)


def is_junit_xml(path: Path) -> bool:
    return path.suffix.lower() == ".xml" and "<testsuite" in read_head(path, 4000)


def classify(path: Path) -> list[str]:
    """The analyzers that apply to one input. A CI log can be both a build log and a logcat."""
    if path.is_dir():
        return ["junit"] if any(is_junit_xml(p) for p in path.rglob("*.xml")) else []
    if path.suffix.lower() == ".zip":
        return ["logcat"] if zipfile.is_zipfile(path) else []
    if path.suffix.lower() == ".xml":
        return ["junit"] if is_junit_xml(path) else []
    text = read_head(path)
    kinds = []
    if GRADLE_RE.search(text):
        kinds.append("gradle")
    if LOGCAT_RE.search(text):
        kinds.append("logcat")
    return kinds


def find_analyzer(kind: str, here: Path) -> Path | None:
    skill, script = ANALYZERS[kind]
    # Installed skills sit side by side; in the hub they are under skills/<area>/<group>/<name>/.
    skill_dir = here.parent.parent
    candidates = [skill_dir.parent / skill / "scripts" / script]
    if len(skill_dir.parents) > 2:
        candidates += sorted(skill_dir.parents[2].glob("*/*/%s/scripts/%s" % (skill, script)))
    return next((c for c in candidates if c.is_file()), None)


def run_json(script: Path, args: list[str]):
    done = subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=600)
    try:
        return json.loads(done.stdout)
    except ValueError:
        detail = (done.stderr or done.stdout).strip().splitlines()
        raise RuntimeError("%s exited %d: %s" % (script.name, done.returncode, detail[-1] if detail else "no output"))


def finding(rank, kind, source, title, evidence="", where="", hint="", step=""):
    return {"rank": rank, "kind": kind, "source": source, "title": redact(title), "evidence": redact(evidence),
            "where": where, "hint": redact(hint), "next_step": redact(step)}


def from_gradle(data, source: str, text: str) -> list[dict]:
    out = [finding(0, "build", source, d["title"], d.get("evidence", ""), "", d.get("cause", ""), d.get("fix", ""))
           for d in data]
    if not out and re.search(r"^(FAILURE: Build failed|BUILD FAILED)", text, re.M):
        wrong = re.search(r"(?ms)^\* What went wrong:\n(.*?)(?=^\* |\Z)", text)
        excerpt = "\n".join(wrong.group(1).strip().splitlines()[:8]) if wrong else ""
        out.append(finding(0, "build", source, "Build failed; the cause matches no known pattern", excerpt,
                           step="Read the full 'What went wrong' section, then rerun the task with --stacktrace."))
    return out


def from_junit(data, source: str) -> list[dict]:
    return [finding(2, "test", source, "%s %s: %s" % (f["test"], f.get("status", "failed"), f.get("message", "")),
                    f.get("type", ""), f.get("at", ""), f.get("cause", ""), f.get("fix", ""))
            for f in data.get("failures", [])]


def from_logcat(data, source: str) -> list[dict]:
    out = []
    for g in data.get("groups", []):
        if g.get("severity") not in ("critical", "high"):
            continue
        fields = g.get("fields", {})
        title = "%s in %s (%dx): %s" % (g.get("type_label", g.get("type")), g.get("process", "?"), g.get("count", 1),
                                        fields.get("Root cause") or g.get("title", ""))
        out.append(finding(1 if g["severity"] == "critical" else 3, "device", source, title,
                           "\n".join(g.get("stack", [])[:6]), fields.get("Top app frame", ""), g.get("hint", ""),
                           "Open the top app frame and check the hint against the code."))
    return out


def analyse(inputs: list[Path], package: str | None, here: Path) -> dict:
    result = {"findings": [], "analysed": [], "skipped": [], "flaky": [], "input_chars": 0}
    junit_inputs = []
    for path in inputs:
        kinds = classify(path)
        if not kinds:
            result["skipped"].append("%s: not recognised as a Gradle log, JUnit XML or logcat" % path)
        files = [p for p in path.rglob("*.xml")] if path.is_dir() else [path]
        if kinds:
            result["input_chars"] += sum(p.stat().st_size for p in files)
        for kind in kinds:
            script = find_analyzer(kind, here)
            if not script:
                result["skipped"].append("%s: install the %s skill to analyse %s input" % (path, ANALYZERS[kind][0], kind))
                continue
            if kind == "junit":
                junit_inputs.append((path, script))
                continue
            try:
                if kind == "gradle":
                    data = run_json(script, ["diagnose", str(path), "--json"])
                    result["findings"] += from_gradle(data, path.name, read_head(path))
                else:
                    args = [str(path), "--json"] + (["--package", package] if package else [])
                    result["findings"] += from_logcat(run_json(script, args), path.name)
                result["analysed"].append("%s (%s)" % (path, kind))
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
                result["skipped"].append("%s: %s" % (path, exc))
    if junit_inputs:  # one call, so reruns across folders are recognised as flaky
        paths = [str(p) for p, _ in junit_inputs]
        try:
            data = run_json(junit_inputs[0][1], ["parse", *paths, "--json"])
            result["findings"] += from_junit(data, ", ".join(Path(p).name for p in paths))
            result["flaky"] = [f["test"] for f in data.get("flaky", [])]
            result["analysed"] += ["%s (junit)" % p for p in paths]
        except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
            result["skipped"].append("%s: %s" % (", ".join(paths), exc))
    result["findings"].sort(key=lambda f: f["rank"])
    return result


def block(text: str) -> str:
    return "```text\n%s\n```" % text.replace("```", "'''")


def render(result: dict) -> str:
    found = result["findings"]
    lines = ["# Triage report", ""]
    if not found:
        lines.append("**No build error, test failure or serious device problem was found in the analysed inputs.** "
                     "That does not prove the run was healthy; check the list of skipped inputs.")
    else:
        count = {k: sum(1 for f in found if f["kind"] == k) for k in ("build", "device", "test")}
        lines.append("**%d finding(s):** %d build, %d device, %d test." % (len(found), count["build"], count["device"],
                                                                          count["test"]))
        lines += ["", "Start with number 1. The order is by kind (build errors, then fatal device problems, then test "
                      "failures), so it is a starting point and not a proven root cause."]
        for number, f in enumerate(found, 1):
            lines += ["", "## %d. %s" % (number, f["title"]), "", "- Source: %s (%s)" % (f["source"], f["kind"])]
            if f["where"]:
                lines.append("- Where: `%s`" % f["where"])
            if f["hint"]:
                lines.append("- Usual cause: %s" % f["hint"])
            if f["next_step"]:
                lines.append("- Next step: %s" % f["next_step"])
            if f["evidence"]:
                lines += ["", block(f["evidence"])]
        top = found[0]
        lines += ["", "## Bug ticket draft", "", "**Title:** %s" % top["title"][:120], "",
                  "**Observed:** see finding 1 (%s)." % top["source"]]
        if top["where"]:
            lines.append("**Location:** `%s`" % top["where"])
        lines += ["**Evidence:**", "", block(top["evidence"] or top["title"]), "",
                  "**Steps to reproduce:** _to be filled in_", "**Expected:** _to be filled in_",
                  "**Build and device:** _to be filled in_", "**Cause:** _not confirmed_"]
    if result["flaky"]:
        lines += ["", "## Flaky tests (failed, then passed)", ""] + ["- %s" % t for t in result["flaky"]]
    lines += ["", "## Coverage", ""] + ["- analysed: %s" % a for a in result["analysed"]]
    lines += ["- **not analysed:** %s" % s for s in result["skipped"]]
    return "\n".join(lines) + "\n"


def cmd_run(opts) -> int:
    inputs = [Path(p) for p in opts.inputs]
    missing = [str(p) for p in inputs if not p.exists()]
    if missing:
        print("error: not found: %s" % ", ".join(missing), file=sys.stderr)
        return 2
    result = analyse(inputs, opts.package, Path(__file__).resolve())
    if not result["analysed"]:
        print("error: nothing could be analysed\n  " + "\n  ".join(result["skipped"]), file=sys.stderr)
        return 2
    report = render(result)
    out = Path(opts.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "TRIAGE.md").write_text(report, encoding="utf-8")
    (out / "triage.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("%s: %d finding(s), %d input(s) not analysed" % (out / "TRIAGE.md", len(result["findings"]),
                                                          len(result["skipped"])))
    read, wrote = result["input_chars"] // 4, len(report) // 4
    print("size: inputs about %d tokens, report about %d tokens (estimated as characters / 4)" % (read, wrote))
    return 1 if result["findings"] else 0


def load_cases(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def cmd_pilot_add(opts) -> int:
    path = Path(opts.file)
    if opts.manual_minutes <= 0 or opts.assisted_minutes <= 0:
        print("error: minutes must be greater than 0", file=sys.stderr)
        return 2
    if any(n is not None and n < 0 for n in (opts.manual_tokens, opts.assisted_tokens)):
        print("error: tokens cannot be negative", file=sys.stderr)
        return 2
    cases = load_cases(path)
    if any(c["case"] == opts.case for c in cases):
        print("error: case %s is already recorded in %s" % (opts.case, path), file=sys.stderr)
        return 2
    cases.append({"case": opts.case, "manual_minutes": opts.manual_minutes,
                  "assisted_minutes": opts.assisted_minutes, "correct": opts.correct, "note": opts.note,
                  "manual_tokens": opts.manual_tokens, "assisted_tokens": opts.assisted_tokens})
    path.parent.mkdir(parents=True, exist_ok=True)
    draft = path.with_name(path.name + ".tmp")  # rewritten whole, so a file with older columns gains the new ones
    with open(draft, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=PILOT_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(cases)
    draft.replace(path)
    print("recorded %s in %s" % (opts.case, path))
    return 0


def summarise(cases: list[dict], rate: float | None = None) -> list[str]:
    manual = [float(c["manual_minutes"]) for c in cases]
    assisted = [float(c["assisted_minutes"]) for c in cases]
    correct = {k: sum(1 for c in cases if c["correct"] == k) for k in ("yes", "partial", "no")}
    saved = sum(manual) - sum(assisted)
    lines = ["cases: %d" % len(cases),
             "median minutes: manual %g, assisted %g" % (statistics.median(manual), statistics.median(assisted)),
             "total minutes: manual %g, assisted %g, saved %g (%.0f%%)"
             % (sum(manual), sum(assisted), saved, 100 * saved / sum(manual)),
             "diagnosis: %d correct, %d partly, %d wrong (%.0f%% correct)"
             % (correct["yes"], correct["partial"], correct["no"], 100 * correct["yes"] / len(cases))]
    counted = [c for c in cases if c.get("manual_tokens") and c.get("assisted_tokens")]
    if counted:
        before = sum(int(c["manual_tokens"]) for c in counted)
        after = sum(int(c["assisted_tokens"]) for c in counted)
        share = " (%.0f%% saved)" % (100 * (before - after) / before) if before else ""
        lines.append("AI tokens on %d of %d cases: without the tool %d, with it %d%s"
                     % (len(counted), len(cases), before, after, share))
    if rate:
        lines.append("labour cost saved on these cases: %.2f (at %g per hour, before AI and tool costs)"
                     % (saved / 60 * rate, rate))
    if len(cases) < MIN_CASES:
        lines.append("WARNING: fewer than %d cases; do not quote these figures yet" % MIN_CASES)
    return lines


def cmd_pilot_report(opts) -> int:
    cases = load_cases(Path(opts.file))
    if not cases:
        print("error: no cases in %s; add some with 'pilot add'" % opts.file, file=sys.stderr)
        return 2
    print("\n".join(summarise(cases, opts.hourly_rate)))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Triage a failed Android build or test run.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    run = sub.add_parser("run", help="analyse logs and results into one report")
    run.add_argument("inputs", nargs="+", help="Gradle log, logcat (.txt, .gz, bugreport .zip), JUnit XML or folder")
    run.add_argument("--package", help="only device problems of this app")
    run.add_argument("--out", default="triage-report")
    run.set_defaults(func=cmd_run)
    pilot = sub.add_parser("pilot", help="measure triage time with and without the tool")
    actions = pilot.add_subparsers(dest="action", required=True)
    add = actions.add_parser("add", help="record one real case")
    add.add_argument("--case", required=True)
    add.add_argument("--manual-minutes", type=float, required=True)
    add.add_argument("--assisted-minutes", type=float, required=True, help="include checking and correcting the result")
    add.add_argument("--correct", choices=("yes", "partial", "no"), required=True)
    add.add_argument("--note", default="")
    add.add_argument("--manual-tokens", type=int, help="AI tokens used without the tool (0 if no AI)")
    add.add_argument("--assisted-tokens", type=int, help="AI tokens used with the tool")
    add.add_argument("--file", default="triage-pilot.csv")
    add.set_defaults(func=cmd_pilot_add)
    rep = actions.add_parser("report", help="summarise the recorded cases")
    rep.add_argument("--file", default="triage-pilot.csv")
    rep.add_argument("--hourly-rate", type=float)
    rep.set_defaults(func=cmd_pilot_report)
    opts = ap.parse_args(argv)
    return opts.func(opts)


if __name__ == "__main__":
    sys.exit(main())
