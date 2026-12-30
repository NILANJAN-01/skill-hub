#!/usr/bin/env python3
"""Measure how well skill-router picks skills, on evals/routing.json.

    python tools/eval_routing.py             # scores for the tuning and the held-out cases
    python tools/eval_routing.py --failures  # also list every wrong answer

Each case is a request and the skills that would be right ([] = none should be suggested).
  right         a right skill picked with medium or high confidence; for [] cases, nothing picked with confidence
  missed        nothing picked with confidence although a skill fits (the agent carries on without it)
  wrong         a wrong skill picked with confidence (worst: it sends the agent the wrong way)

Standard library only. Reads the skills of this checkout and nothing else.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "evals" / "routing.json"
ROUTER = ROOT / "skills" / "generic" / "hub" / "skill-router" / "scripts" / "route.py"
# The gate stops a change that makes routing worse. Raise the numbers when the router gets better.
MIN_ACCURACY = {False: 0.95, True: 0.70}     # held out: no / yes
MAX_WRONG = 0.10                             # share of requests sent to a wrong skill with confidence


def load_router():
    spec = importlib.util.spec_from_file_location("hub_skill_router", ROUTER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def grade(case: dict, part: dict) -> str:
    confident = part["skill"] if part["confidence"] in ("high", "medium") else None
    if confident is None:
        return "missed" if case["ok"] else "right"
    return "right" if confident in case["ok"] else "wrong"


def evaluate(cases: list) -> list:
    """[(case, verdict, routed part)] for every case."""
    router = load_router()
    registry, hints = router.scan([str(ROOT / "skills")], defaults=False), router.load_hints()
    out = []
    for case in cases:
        part = router.route(case["ask"], registry, hints, stack=set(case.get("stack", [])))["parts"][0]
        out.append((case, grade(case, part), part))
    return out


def summary(results: list) -> dict:
    counts = {v: sum(1 for _, verdict, _ in results if verdict == v) for v in ("right", "missed", "wrong")}
    return dict(counts, total=len(results), accuracy=round(counts["right"] / max(len(results), 1), 3))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--failures", action="store_true", help="list every wrong or missed answer")
    ap.add_argument("--gate", action="store_true", help="exit 1 when a score is below MIN_ACCURACY or above MAX_WRONG")
    args = ap.parse_args()
    failed = False
    results = evaluate(json.loads(CASES.read_text(encoding="utf-8"))["cases"])
    for label, held in (("tuning", False), ("held out", True)):
        group = [r for r in results if bool(r[0].get("holdout")) == held]
        s = summary(group)
        print(f"{label:<9} {s['right']}/{s['total']} right ({s['accuracy']:.0%}), {s['missed']} missed, {s['wrong']} wrong")
        if args.gate and (s["accuracy"] < MIN_ACCURACY[held] or s["wrong"] / s["total"] > MAX_WRONG):
            print(f"   too low: needs {MIN_ACCURACY[held]:.0%} right and at most {MAX_WRONG:.0%} wrong")
            failed = True
        for case, verdict, part in group if args.failures else []:
            if verdict != "right":
                print(f"   {verdict:<6} {case['ask']!r} {case.get('stack', '')} -> {part['skill']} "
                      f"({part['confidence']}, {', '.join(part['matched'])}); right: {case['ok'] or 'none'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
