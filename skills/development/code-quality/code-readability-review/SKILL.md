---
name: code-readability-review
description: "Review code (often AI-written) so a human can read and review it: flags missing or useless doc comments, vague names, long or deeply nested functions, flag parameters and magic numbers in changed lines, maps who calls each changed function, applies safe doc fixes, asks before risky ones, verifies with tests and writes a reviewer guide. Use when asked to review code for readability, make AI-written code human readable, or prepare a diff or PR for human review."
license: MIT
compatibility: The checker needs Python 3.8+ (standard library only); git for reviewing changes (named files work without it). Works with any agent that can run Python. Python is parsed fully; Kotlin, Java, TypeScript and JavaScript are read by pattern.
metadata:
  title: "Code readability review: review, fix and explain changed code"
  category: code-quality-tools
---

# Code readability review

Make a change easy for a human to review: every changed function and class has a true doc comment, plain names and a shape a reader can follow, and the reviewer gets a guide that says what changed, why, and who calls it.

`scripts/`, `references/` and `assets/` are inside this skill's folder.

## When to use

- "Review this for readability", "make this code human readable", "clean up what the agent wrote".
- Before a pull request or a human review of AI-written code: produce the reviewer guide.
- As a gate: fail a pre-commit hook or CI job when changed code has readability findings.
- "The AI writes code without docs": make every agent follow the rules on every change (see below).

## When NOT to use

- Hunting bugs, security holes or wrong behaviour: use a bug or security review. This skill checks readability only.
- Documenting a whole untouched repo or writing a README: `code-documentation`.
- Formatting and lint errors: `lint-checker` and `coding-standards`.
- Redesigning modules: `software-design-guardrails`, `deep-modules`.

## Safety rules for the agent

- Never commit, push, stash, reset or check out files. Fixes stay in the working tree for the user to read in their diff.
- A **safe** fix changes only comments and doc comments. If a fix would touch code, it is risky.
- Apply a **risky** fix (rename, split, extract constant, change parameters) only after the user approves that finding by number or says "all risky".
- To undo your fix, reverse your own edit. Never restore a file from git: it would also throw away the user's uncommitted work.
- Write in a doc only what you verified in the code, its callers or its tests. Unknown intent becomes a question in the report, not a guess.
- Before renaming a public function, class or parameter, check names used outside the code (reflection, serialization, routes, config, other repos) and say so if you cannot rule them out.

## Procedure

1. **Pick the scope.** The default is the uncommitted changes. Ask only if unclear.
   ```bash
   python scripts/review_check.py scan                  # uncommitted (staged, unstaged, new files)
   python scripts/review_check.py scan --base main      # whole branch since main, plus uncommitted
   python scripts/review_check.py scan src/billing/     # whole files or folders, no git needed
   ```
   Only functions that overlap changed or deleted lines are reviewed; a class only when its header or doc changed. Test files count as callers and are reviewed only when you name them.
2. **Read the findings and the call map.** Use `--format json` if you need to parse the result. Each finding is `safe` or `risky`. The call map lists, for each changed item, who calls it and which project functions it calls. `exact` means Python with one definition of that name. Anything `best effort` must be checked with a text search before you rely on it.
3. **Read the code.** Read each changed item, its callers and its tests. The doc comments you write depend on what callers expect.
4. **Apply the safe fixes.** Follow [references/rules.md](references/rules.md) for each rule: add missing docs, replace docs that only repeat the name, fix stale or missing parameter entries, and delete comments that repeat the code (or rewrite them to say *why*). Use the project's doc style.
5. **Propose the risky fixes.** List them numbered, each with the fix you suggest and what it touches (callers from the call map). Wait for the user's choice. When a finding is intended (for example a boolean flag in a public API), mark it skipped with the reason.
6. **Apply the approved risky fixes**, one at a time, updating every call site. After a rename, search the whole repository for the old name.
7. **Verify.**
   ```bash
   python scripts/review_check.py detect-tests          # guesses the test and build commands
   ```
   Run the tests or build, then run `scan` again. If a fix breaks something, undo that fix and mark it `reverted` with the error. If no command is found, ask the user for one. Without one, keep only the safe fixes, mark the report **not verified by tests**, and apply no risky fix.
8. **Write the report.**
   ```bash
   python scripts/review_check.py scan --format md --out <temp folder>/readability-review.md
   ```
   The report has a summary, a reviewer guide with the call map, a findings table and a verification section. Fill in what only you know: for each file, one or two sentences on what it does now and **why** it changed. Set each finding's Status to `applied`, `waiting`, `skipped` (with reason) or `reverted`. List the commands you ran and their results. Show it to the user. It can go straight into a PR description.

The checker finds the problems a script can see. It does not judge whether a doc is true or a name is apt. Read the code, and never write filler to clear a finding.

## Make agents follow the rules while they write code

A skill loads only when a request matches it, so "build a login page" does not load this one, and the agent writes code by its own habits. To make every agent in a project follow the rules on **every** change, put them in the instruction files agents read at the start of each session:

```bash
python scripts/install_rules.py install --project <project folder>           # dry run: prints the plan
python scripts/install_rules.py install --project <project folder> --hook --yes
```

It writes a marked rules block ([assets/rules-block.md](assets/rules-block.md)) into `AGENTS.md` (created if missing) and into the other agent instruction files the project already has (`GEMINI.md`, `.github/copilot-instructions.md`, and others), unless a file just points at `AGENTS.md`. Name more files with `--also`. It also copies the checker to `tools/review_check.py` (`--vendor` changes the folder). `--hook` adds a git pre-commit hook that blocks commits whose staged changes lack docs or have stale docs. That hook is the one check an agent cannot skip. Running it again updates everything in place. `status` shows what is installed, and `remove --hook --yes` takes it all out. Without `--yes` nothing is written. A hook or checker the script did not write is never replaced.

Ask the user before running it with `--yes`: it changes their project's files. Agents read these files when a session starts, so open sessions must be reloaded.

## As a sub-agent

[assets/reviewer-agent.md](assets/reviewer-agent.md) is a ready brief for a separate reviewer agent, so a long review does not fill the main conversation. If your agent supports custom sub-agents or modes, create one from it, adapting the header to the format your agent uses. Otherwise follow the procedure above directly.

## As a gate in hooks and CI

```bash
python scripts/review_check.py scan --staged --only safe --no-call-map --fail-on safe   # pre-commit
python scripts/review_check.py scan --base origin/main --fail-on safe   # CI on a pull request
```

`--fail-on` takes `safe`, `risky` or `any`. Exit codes: 0 clean, 1 a finding of that kind exists, 2 error. Start with `safe`, because risky findings often need human judgement. In CI, fetch the base branch first (`git fetch origin main`), or the merge base cannot be found.

## Limits per project

`python scripts/review_check.py config` prints the defaults: 40 code lines per function, nesting 3, 5 parameters, numbers 0, 1 and 2 allowed, and a list of vague names. Save changes as `.readability-review.json` at the project root. Keys: `max_function_lines`, `max_nesting`, `max_params`, `allowed_numbers`, `vague_names`, `extra_vague_names`, `disabled_rules`.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `not inside a git repository` | Name the files or folders to review, or run inside the repo |
| `merge-base ... failed` in CI | Fetch the base branch, or check out with full history |
| Callers missing (Kotlin, Java, TS, JS) | Read by pattern: check with a text search; calls written as a trailing lambda without parentheses are missed |
| A caller list full of unrelated calls | The name is common (`get`, `add`, `run`); the confidence says so. Check the call sites by hand |
| `not read: ...` | The file has a syntax error or is too large; review it by hand |
| Too many findings on old code | Review the diff, not whole files; raise limits in `.readability-review.json` |

## References

- [references/rules.md](references/rules.md): every rule, why it matters, and how to fix it safely, with examples
