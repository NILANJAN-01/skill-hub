#!/usr/bin/env python3
"""Run the shell examples in skills and fail when one does not work.

    python tools/verify_examples.py                 # every git-* skill
    python tools/verify_examples.py git-branching   # only these skills

In a verified skill's SKILL.md and its references/<topic>/guide.md files:
  ```bash   is run, each block in a fresh copy of a sample git repository
  ```sh     is only syntax-checked (network, server, administrator or interactive commands)
A line whose comment says "fails" or "conflicts" must exit non-zero; every other line must succeed.

Each block runs with its own HOME and git configuration, without prompts and with network transports
turned off for git. It is still real shell: only verify skills you have read.

Needs git and bash (on Windows, Git Bash). Standard library only.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREFIX = "git-"
BLOCK = re.compile(r"^([ \t]*)```(bash|sh)[ \t]*\n(.*?)^\1```[ \t]*$", re.M | re.S)
MUST_FAIL = re.compile(r"#.*\b(conflicts?|fails?)\b", re.I)
BROKEN = re.compile(r"unknown (option|switch)|syntax error|command not found|is not a git command")

FIXTURE = r"""
set -e
cat > "$HOME/.gitconfig" <<'EOF'
[user]
    name = Test User
    email = test@example.com
[init]
    defaultBranch = main
[protocol "file"]
    allow = always
[core]
    autocrlf = false
EOF
git init -q --bare origin.git
git init -q --bare backup.git
git init -q lib
cd lib; echo "lib" > lib.txt; git add .; git commit -qm "Add lib"; cd ..
git clone -q --bare lib lib.git
git init -q work; cd work
printf '# Demo\n\nHello world\n' > README.md
printf 'def greet(name):\n    return "hi " + name\n' > app.py
git add .; git commit -qm "Initial commit"
mkdir src; printf 'int main(void) {\n    return 0;\n}\n' > src/main.c
git add .; git commit -qm "Add C entry point"
git tag v0.9
printf '*.log\nbuild/\n' > .gitignore
git add .; git commit -qm "Ignore logs"
git tag -a v1.0 -m "Release 1.0"
git branch merged-branch
git branch old-name
git switch -qc feature; echo "feature" > feature.txt; git add .; git commit -qm "Add feature file"
echo "more" >> feature.txt; git commit -qam "Extend feature"
git switch -q main
git switch -qc topic; printf '# Demo\n\nHello from topic\n' > README.md; git commit -qam "Topic greeting"
git switch -q main
printf '# Demo\n\nHello from main\n' > README.md; git commit -qam "Fix greeting"
git remote add origin ../origin.git
git push -q origin main feature topic --tags
git branch -q --set-upstream-to=origin/main main
git remote set-head origin main
"""


def is_verified(name: str, text: str) -> bool:
    """True when a default run of this tool executes at least one example of the skill."""
    return name.startswith(PREFIX) and any(lang == "bash" for lang, _ in blocks_of(text))


def example_files(skill_dir: Path) -> list[Path]:
    """The files of a skill whose examples are checked: SKILL.md and each topic guide."""
    return [skill_dir / "SKILL.md", *sorted(skill_dir.glob("references/*/guide.md"))]


def example_text(skill_dir: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in example_files(skill_dir))


def find_bash() -> str | None:
    git = shutil.which("git")
    if os.name == "nt" and git:
        # Git Bash, not the WSL launcher that "bash" may resolve to on Windows.
        for parent in Path(git).resolve().parents:
            candidate = parent / "bin" / "bash.exe"
            if candidate.is_file():
                return str(candidate)
    return shutil.which("bash")


def environment(home: Path) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    h = home.as_posix()
    env.update(HOME=h, USERPROFILE=str(home), XDG_CONFIG_HOME=h + "/xdg", GIT_CONFIG_GLOBAL=h + "/.gitconfig",
               GIT_CONFIG_NOSYSTEM="1", GIT_EDITOR="true", GIT_SEQUENCE_EDITOR="true", GIT_PAGER="cat", PAGER="cat",
               GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never", GIT_ALLOW_PROTOCOL="file")
    return env


def run_bash(bash: str, script: str, cwd: Path, env: dict):
    return subprocess.run([bash, "--noprofile", "--norc"], input=script.encode("utf-8"), cwd=str(cwd), env=env,
                          capture_output=True, timeout=120)


def blocks_of(text: str) -> list[tuple[str, str]]:
    return [(lang, "".join(line[len(indent):] + "\n" for line in body.splitlines()))
            for indent, lang, body in BLOCK.findall(text)]


def make_fixture(bash: str, work: Path) -> Path:
    base = work / "base"
    (base / "home").mkdir(parents=True)
    done = run_bash(bash, FIXTURE, base, environment(base / "home"))
    if done.returncode:
        raise RuntimeError("cannot build the sample repository: " + done.stderr.decode(errors="replace"))
    return base


def remove(path: Path) -> None:
    def writable(func, target, _):
        os.chmod(target, stat.S_IWRITE)
        func(target)
    shutil.rmtree(path, onerror=writable)


def check_block(bash: str, base: Path, box: Path, lang: str, body: str) -> list[str]:
    if lang == "sh":
        done = subprocess.run([bash, "-n"], input=body.encode("utf-8"), capture_output=True)
        return ["syntax: " + done.stderr.decode(errors="replace").strip()] if done.returncode else []
    shutil.copytree(base, box)
    script = "trap 'rc=$?; echo \"@@FAIL $rc line $LINENO\" >&2' ERR\n" + body
    try:
        err = run_bash(bash, script, box / "work", environment(box / "home")).stderr.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return ["timed out"]
    finally:
        if box.exists():
            remove(box)
    lines = body.splitlines()
    failed = {int(n) - 2: code for code, n in re.findall(r"@@FAIL (\d+) line (\d+)", err)}
    tail = " | ".join(line for line in err.splitlines() if not line.startswith("@@"))[-300:]
    problems = ["marked as failing but succeeded: " + line
                for i, line in enumerate(lines) if MUST_FAIL.search(line) and i not in failed]
    for i, code in sorted(failed.items()):
        line = lines[i] if 0 <= i < len(lines) else "?"
        if not MUST_FAIL.search(line):
            problems.append("exit %s: %s -> %s" % (code, line, tail))
    if BROKEN.search(err):
        problems.append("shell or git rejected a command: " + tail)
    return problems


def verify(skills: list[tuple[str, str]], bash: str, jobs: int = 4) -> dict:
    """skills: (name, SKILL.md text). Returns name -> {"run", "syntax", "problems"}."""
    work = Path(tempfile.mkdtemp(prefix="verify-examples-"))
    try:
        base = make_fixture(bash, work)
        tasks = [(name, n, lang, body) for name, text in skills for n, (lang, body) in enumerate(blocks_of(text), 1)]
        results = {name: {"run": 0, "syntax": 0, "problems": []} for name, _ in skills}
        with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
            done = pool.map(lambda t: check_block(bash, base, work / ("%s-%d" % (t[0], t[1])), t[2], t[3]), tasks)
            for (name, n, lang, _), problems in zip(tasks, done):
                results[name]["run" if lang == "bash" else "syntax"] += 1
                results[name]["problems"] += ["block %d: %s" % (n, p) for p in problems]
        return results
    finally:
        remove(work)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run the shell examples in skills.")
    ap.add_argument("skills", nargs="*", help="skill names (default: every %s* skill)" % PREFIX)
    ap.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 4))
    opts = ap.parse_args(argv)
    found = {p.parent.name: p for p in sorted(ROOT.glob("skills/*/*/*/SKILL.md"))}
    names = opts.skills or [n for n in found if n.startswith(PREFIX)]
    unknown = [n for n in names if n not in found]
    if unknown:
        print("error: no such skill: %s" % ", ".join(unknown), file=sys.stderr)
        return 2
    bash = find_bash()
    if not bash or not shutil.which("git"):
        print("error: needs git and bash", file=sys.stderr)
        return 2
    docs = []
    for n in names:                      # one entry per file, so a failure names the guide it is in
        for p in example_files(found[n].parent):
            docs.append((n if p.name == "SKILL.md" else f"{n}/{p.parent.name}", p.read_text(encoding="utf-8")))
    results = verify(docs, bash, max(1, opts.jobs))
    for name, r in results.items():
        if r["problems"]:
            print("FAIL %s\n    %s" % (name, "\n    ".join(r["problems"])))
    bad = sum(1 for r in results.values() if r["problems"])
    print("examples: %d file(s), %d block(s) run, %d syntax-checked, %d file(s) failing"
          % (len(results), sum(r["run"] for r in results.values()), sum(r["syntax"] for r in results.values()), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
