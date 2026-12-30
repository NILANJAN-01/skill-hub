#!/usr/bin/env python3
"""Measure whether a skill helps: the same task with and without it, checked by a script.

    python tools/hub.py eval bug-diagnosis                  # show what would run, and the most it can cost
    python tools/hub.py eval bug-diagnosis --yes            # run it (uses your agent account)
    python tools/hub.py eval --all --yes --trials 5
    python tools/hub.py eval bug-diagnosis --check-cases    # test the checks themselves, no agent, no cost

A case is evals/skills/<skill>/<case>/ with:
    prompt.txt     what the user asks; it never names the skill
    workspace/     the files the agent starts with
    solution/      files of a correct answer, laid over workspace/ to prove that the check can pass
    check.py       run as `python check.py <workspace> <original workspace>`; prints a JSON list of
                   {"name": ..., "ok": true|false}. The agent never sees it.

Every trial gets its own temporary copy. A trial passes when every check is ok. Results go to
evals/results/<skill>.json, which build_catalog.py shows in the catalog, including when there is no gain.

The default agent is `claude -p`. For another one give --agent-cmd: a command that takes the request on stdin and works
in the current folder, and --skills-dir, the project folder it reads skills from. Standard library only.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime
import hashlib
import json
import math
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from hublib import ROOT, skill_dirs

CASES = ROOT / "evals" / "skills"
RESULTS = ROOT / "evals" / "results"
DEFAULT_MODEL = "claude-haiku-5-5"
ARMS = ("without", "with")
SIGNIFICANT = 0.05       # chance of a difference this large if the skill did nothing (Fisher's exact test)
ENOUGH_TRIALS = 5        # per arm; with fewer, "no difference" is not evidence of no gain
TOOLS = ("Read,Edit,Write,Glob,Grep,Skill,Bash(python:*),Bash(git diff:*),Bash(git log:*),Bash(ls:*),Bash(cat:*),"
         "Bash(cd:*),Bash(tail:*),Bash(head:*),Bash(grep:*),PowerShell(python:*),PowerShell(Set-Location:*),"
         "Bash(echo:*),Bash(find:*)")


def cases_of(skill: str) -> list:
    folder = CASES / skill
    return sorted(p for p in folder.iterdir() if (p / "check.py").is_file()) if folder.is_dir() else []


def content_hash(folder: Path) -> str:
    """Identifies the version of a skill or its cases, so an old result is not shown for a changed one."""
    digest = hashlib.sha256()
    files = {p.relative_to(folder).as_posix(): p for p in folder.rglob("*")
             if p.is_file() and "__pycache__" not in p.parts}
    for name, path in sorted(files.items()):         # by text: Windows sorts Path objects without regard to case
        digest.update(name.encode())
        digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()[:16]


def chance(pass_a: int, n_a: int, pass_b: int, n_b: int) -> float:
    """One-sided Fisher exact test: how often b would do this much better than a by luck alone."""
    total, passed = n_a + n_b, pass_a + pass_b
    ways = math.comb(total, passed)
    return sum(math.comb(n_b, k) * math.comb(n_a, passed - k)
               for k in range(pass_b, min(n_b, passed) + 1) if passed - k <= n_a) / ways


def verdict(without: tuple, with_: tuple) -> str:
    """helps / hurts / too easy / no gain / inconclusive, from (passed, trials) of each arm."""
    if not without[1] or not with_[1]:
        return "inconclusive"
    if chance(*without, *with_) <= SIGNIFICANT:
        return "helps"
    if chance(*with_, *without) <= SIGNIFICANT:
        return "hurts"
    if without[0] == without[1]:
        return "too easy"                    # the agent needs no help here, so this task cannot show a gain
    return "no gain" if min(without[1], with_[1]) >= ENOUGH_TRIALS else "inconclusive"


def run_check(case: Path, workspace: Path) -> list:
    """The case's checks on a finished workspace; a crash of the check script is an error, not a failed trial."""
    done = subprocess.run([sys.executable, str(case / "check.py"), str(workspace), str(case / "workspace")],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    try:
        checks = json.loads(done.stdout)
        assert checks and all(isinstance(c["ok"], bool) and c["name"] for c in checks)
        return checks
    except (ValueError, AssertionError, KeyError, TypeError):
        raise RuntimeError(f"{case.name}/check.py did not print a list of checks:\n{done.stdout}{done.stderr}") from None


def with_requires(skill: str, index: dict) -> list:
    """The skill and the skills its frontmatter requires."""
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    requires = {s["name"]: s.get("requires", []) for s in catalog["skills"]}
    out, todo = [], [skill]
    while todo:
        name = todo.pop()
        if name in index and name not in out:
            out.append(name)
            todo += requires.get(name, [])
    return out


def agent_command(args) -> list:
    if args.agent_cmd:
        return shlex.split(args.agent_cmd)
    exe = shutil.which("claude")
    if not exe:
        sys.exit("claude was not found; give another agent with --agent-cmd")
    return [exe, "-p", "--model", args.model, "--output-format", "json", "--setting-sources", "project",
            "--strict-mcp-config", "--no-session-persistence", "--permission-mode", "dontAsk",
            "--allowedTools", TOOLS, "--max-budget-usd", str(args.max_usd)]


def trial(case: Path, arm: str, skills: list, index: dict, command: list, args) -> dict:
    """One run of the agent in a fresh copy of the workspace. {"arm", "ok", "checks", "cost", "seconds", "error"}"""
    with tempfile.TemporaryDirectory(prefix="skill-eval-", ignore_cleanup_errors=True) as tmp:
        work = Path(tmp) / "project"
        shutil.copytree(case / "workspace", work)
        for name in skills if arm == "with" else []:
            shutil.copytree(index[name], work / args.skills_dir / name, ignore=shutil.ignore_patterns("__pycache__"))
        env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") or k == "CLAUDE_CONFIG_DIR"}
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        started = datetime.datetime.now()
        out = {"case": case.name, "arm": arm, "ok": False, "checks": [], "cost": None, "error": ""}
        try:
            done = subprocess.run(command, input=(case / "prompt.txt").read_text(encoding="utf-8"), cwd=work, env=env,
                                  capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=args.timeout)
        except subprocess.TimeoutExpired:
            return dict(out, error=f"no answer after {args.timeout} s")
        out["seconds"] = round((datetime.datetime.now() - started).total_seconds())
        try:
            report = json.loads(done.stdout)
            out["cost"], out["turns"] = report.get("total_cost_usd"), report.get("num_turns")
            if report.get("is_error"):
                out["error"] = str(report.get("result") or report.get("subtype"))[:300]
        except (ValueError, AttributeError):
            if done.returncode:
                out["error"] = (done.stderr or done.stdout).strip()[-300:] or f"exit code {done.returncode}"
        if out["error"]:
            return out
        shutil.rmtree(work / args.skills_dir, ignore_errors=True)      # the skill's own files are not the answer
        out["checks"] = run_check(case, work)
        out["ok"] = all(c["ok"] for c in out["checks"])
        if args.keep and not out["ok"]:
            target = Path(tempfile.mkdtemp(prefix=f"{case.parent.name}-{arm}-", dir=args.keep))
            shutil.copytree(work, target, dirs_exist_ok=True)
            (target / "agent-output.txt").write_text(done.stdout, encoding="utf-8")
        return out


def summarise(skill: str, trials: list, args, index: dict) -> dict:
    arms = {}
    for arm in ARMS:
        done = [t for t in trials if t["arm"] == arm and not t["error"]]
        costs = [t["cost"] for t in done if t["cost"] is not None]
        checks = [c["ok"] for t in done for c in t["checks"]]
        arms[arm] = {"passed": sum(t["ok"] for t in done), "trials": len(done),
                     "checks_ok": round(sum(checks) / len(checks), 3) if checks else None,
                     "mean_usd": round(sum(costs) / len(costs), 4) if costs else None}
    return {"skill": skill, "status": verdict(*((arms[a]["passed"], arms[a]["trials"]) for a in ARMS)),
            "agent": args.agent_cmd or "claude -p", "model": args.model if not args.agent_cmd else args.model_name,
            "date": datetime.date.today().isoformat(), "skill_hash": content_hash(index[skill]),
            "cases_hash": content_hash(CASES / skill), "cases": len({t["case"] for t in trials}), "arms": arms,
            "errors": sum(bool(t["error"]) for t in trials), "trials": trials}


def check_cases(skills: list) -> int:
    """Each check must fail on the untouched workspace and pass on the case's solution."""
    bad = 0
    for case in [c for s in skills for c in cases_of(s)]:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "project"
            shutil.copytree(case / "workspace", work)
            before = all(c["ok"] for c in run_check(case, work))
            shutil.copytree(case / "solution", work, dirs_exist_ok=True)
            failed = [c["name"] for c in run_check(case, work) if not c["ok"]]
        problem = "passes without any work" if before else f"solution fails: {', '.join(failed)}" if failed else ""
        bad += bool(problem)
        print(f"  {'FAIL' if problem else 'ok  '}  {case.parent.name}/{case.name}  {problem}")
    return 1 if bad else 0


def show(result: dict) -> None:
    a = result["arms"]
    parts = [f"{arm} {a[arm]['passed']}/{a[arm]['trials']} passed"
             + (f", ${a[arm]['mean_usd']:.3f} each" if a[arm]["mean_usd"] is not None else "") for arm in ARMS]
    print(f"{result['skill']}: {result['status']}  ({'; '.join(parts)}"
          + (f"; {result['errors']} run(s) failed" if result["errors"] else "") + ")")


def add_arguments(ap: argparse.ArgumentParser) -> None:
    ap.add_argument("skill", nargs="*")
    ap.add_argument("--all", action="store_true", help="every skill that has cases")
    ap.add_argument("--trials", type=int, default=3, help="runs per case, with and without the skill (default 3)")
    ap.add_argument("--jobs", type=int, default=4, help="agent runs at the same time (default 4)")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--max-usd", type=float, default=0.3, help="limit per run, for agents that support one")
    ap.add_argument("--timeout", type=int, default=420, help="seconds per run")
    ap.add_argument("--agent-cmd", default="", help="another agent: reads the request on stdin, works in the current folder")
    ap.add_argument("--model-name", default="", help="with --agent-cmd: the model to record")
    ap.add_argument("--skills-dir", default=".claude/skills", help="project folder the agent reads skills from")
    ap.add_argument("--check-cases", action="store_true", help="test the checks against the bundled solutions; no agent")
    ap.add_argument("--keep", default="", metavar="FOLDER", help="save the workspace of every failed trial there")
    ap.add_argument("--yes", action="store_true", help="run it; without this only the plan is shown")


def run(args) -> int:
    known = sorted(p.name for p in CASES.iterdir() if cases_of(p.name)) if CASES.is_dir() else []
    skills = known if args.all or (args.check_cases and not args.skill) else args.skill
    missing = [s for s in skills if s not in known]
    if missing or not skills:
        print(f"No eval cases for: {', '.join(missing) or 'nothing named'}. Skills with cases: {', '.join(known)}")
        return 2
    if args.check_cases:
        return check_cases(skills)
    index = {d.name: d for d in skill_dirs()}
    plan = [(s, c, arm) for s in skills for c in cases_of(s) for _ in range(args.trials) for arm in ARMS]
    print(f"{len(plan)} agent runs for {', '.join(skills)}, at most ${len(plan) * args.max_usd:.2f}. The agent may edit "
          "files and run Python in a temporary folder.")
    if not args.yes:
        print("Nothing was run. Add --yes to start.")
        return 0
    if args.keep:
        Path(args.keep).mkdir(parents=True, exist_ok=True)
    command, done = agent_command(args), {s: [] for s in skills}
    needed = {s: with_requires(s, index) for s in skills}
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        futures = {pool.submit(trial, c, arm, needed[s], index, command, args): s for s, c, arm in plan}
        for f in concurrent.futures.as_completed(futures):
            t = f.result()
            done[futures[f]].append(t)
            print(f"  {futures[f]} {t['arm']:<8} {'pass' if t['ok'] else t['error'] or 'fail'}  "
                  + ", ".join(c["name"] for c in t["checks"] if not c["ok"]), flush=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    for s in skills:
        result = summarise(s, sorted(done[s], key=lambda t: (t["case"], t["arm"])), args, index)
        if not any(result["arms"][a]["trials"] for a in ARMS):
            print(f"{s}: every run failed; nothing recorded")
            continue
        (RESULTS / f"{s}.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
        show(result)
    return 0


def catalog_status(skill_dir: Path) -> dict:
    """What the catalog says about a skill: {} when it was never measured, "outdated" when it or its cases changed since."""
    try:
        r = json.loads((RESULTS / f"{skill_dir.name}.json").read_text(encoding="utf-8"))
        arms = {a: [r["arms"][a]["passed"], r["arms"][a]["trials"]] for a in ARMS}
        current = (r["skill_hash"] == content_hash(skill_dir)
                   and r["cases_hash"] == content_hash(CASES / skill_dir.name))
        return {"status": r["status"] if current else "outdated", **arms, "model": r["model"], "date": r["date"]}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    add_arguments(ap)
    return run(ap.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
