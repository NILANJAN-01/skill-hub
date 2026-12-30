#!/usr/bin/env python3
"""Turn low / likely / high guesses for each task into an honest range for the whole piece of work.

    python estimate.py tasks.csv
    python estimate.py tasks.csv --hours-per-day 5 --json

tasks.csv has the columns task,low,likely,high (in hours). Optional: chance, the percentage that the task is needed
at all (default 100), for risks. The total is simulated many times with a fixed seed, so the same file always gives
the same answer. Tasks are taken as one person's work, one after the other. Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from pathlib import Path

RUNS = 20000


def read_tasks(path: Path) -> list:
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    tasks = []
    for n, row in enumerate(rows, 2):
        row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if not isinstance(v, list)}
        try:
            low, likely, high = (float(row[k]) for k in ("low", "likely", "high"))
            chance = float(row.get("chance") or 100)
        except (KeyError, ValueError):
            raise ValueError(f"line {n}: needs numbers in low, likely and high") from None
        if not 0 <= low <= likely <= high or not 0 <= chance <= 100:
            raise ValueError(f"line {n}: needs low <= likely <= high, and a chance from 0 to 100")
        tasks.append({"task": row.get("task", f"line {n}"), "low": low, "likely": likely, "high": high, "chance": chance})
    if not tasks:
        raise ValueError("no tasks")
    return tasks


def simulate(tasks: list, runs: int = RUNS, seed: int = 1) -> dict:
    rng = random.Random(seed)
    totals = sorted(sum(rng.triangular(t["low"], t["high"], t["likely"]) for t in tasks
                        if t["chance"] >= 100 or rng.random() * 100 < t["chance"]) for _ in range(runs))
    spread = sorted(tasks, key=lambda t: -(t["high"] - t["low"]) * t["chance"])
    return {"tasks": len(tasks), "sum_of_likely": round(sum(t["likely"] for t in tasks if t["chance"] >= 50), 1),
            **{f"p{p}": round(totals[int(runs * p / 100)], 1) for p in (50, 80, 95)},
            "most_uncertain": [t["task"] for t in spread[:3] if t["high"] > t["low"]]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file", type=Path)
    ap.add_argument("--hours-per-day", type=float, default=5, help="focused hours in a working day (default 5)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.hours_per_day <= 0:
        ap.error("--hours-per-day must be more than 0")
    try:
        result = simulate(read_tasks(args.file))
    except (OSError, ValueError) as e:
        print(f"{args.file}: {e}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    print(f"{result['tasks']} task(s); the likely values add up to {result['sum_of_likely']} h")
    for p, words in ((50, "as likely late as early"), (80, "a fair promise"), (95, "a safe promise")):
        hours = result[f"p{p}"]
        print(f"  {p}%  {hours:>7} h  {hours / args.hours_per_day:>6.1f} days   {words}")
    if result["most_uncertain"]:
        print("Most uncertain, so look into these first: " + "; ".join(result["most_uncertain"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
