---
name: bug-diagnosis
description: "Find the real cause of a bug before fixing it: make one command that fails because of the bug, shrink it, test ranked theories one at a time, then fix with a regression test. Use when something is broken, wrong, flaky, slow, throws an error or used to work, in any language, and the cause is not obvious."
license: MIT
compatibility: Works with any agent, language and platform. Needs permission to run the project.
metadata:
  title: "Bug diagnosis: reproduce, explain, then fix"
  category: spec-driven-tools
---

# Bug diagnosis

**The failure this prevents:** a confident theory, a plausible patch, and the bug still there next week.

## When to use

- Wrong results, exceptions, hangs, flaky behaviour or slowness whose cause you cannot point to.

## When NOT to use

- The error message names the line and the fix is plain. Fix it, add the test.
- A platform tool reads the evidence better. Use it first, then come back here with its findings: `android-logcat-analyzer` for logcat, `playwright-debugging`, `cypress-run-debug`, `pytest-run-debug`, `junit-run-reports` or `robotframework-results` for failed runs, `gitlab-ci-debugging` for pipelines.

## Procedure

### 1. Make it fail on demand

Get **one command** that shows the user's exact symptom. No theory before this exists.

Try, in order: a failing test; a request or command with fixed input; a scripted browser or device run; replaying a captured request, log or file; a small program that calls just the failing part; comparing an old version with the new one.

It is good enough when it is:
- **Right:** it fails because of *this* bug and will pass when the bug is gone.
- **Repeatable:** for a flaky bug, loop it and record the rate ("7 of 50"). Raise the rate with load, repeated runs or fixed timing until changes are visible.
- **Quick:** seconds if possible. You will run it many times.

Cannot reproduce it? Stop and say what you tried. Ask for the environment, a log with timestamps, a recording, or permission to add temporary logging. Do not guess a fix.

### 2. Shrink it

Remove input, configuration and code one piece at a time and rerun. Keep only what is needed for the failure. If it used to work, `git bisect run <command>` finds the commit.

### 3. Rank theories

Write three to five causes, most likely first, each with a prediction: "If the cache is stale, clearing it before the call makes the test pass." A theory with no prediction cannot be tested, so drop it. Show the list to the user; they may know the answer. Carry on without waiting if they are away.

### 4. Test one theory at a time

Change one thing per run. Prefer a debugger or one well-placed log line to logging everywhere. Tag temporary logs (`DBG-1a2b`) so one search removes them. For slowness, measure first: a profiler or query plan, not intuition.

You have the cause when you can turn the bug **on and off** and explain why each step leads to the symptom. "It went away" is not a cause.

### 5. Fix it

1. Turn the small reproduction into a regression test and watch it fail.
2. Fix the cause, not the place where it became visible. A null check over a value that must never be null hides the bug.
3. Watch the test pass, then rerun the *original* failing command from step 1.
4. Search for the same mistake elsewhere. Report it; fix it only if the user agrees.
5. Remove the temporary logs and files.

**Finished when:** the original command passes, a test would catch the bug's return, and you can say in two sentences what was wrong and why the fix is right.

## Report

> **Cause:** ... **Evidence:** the command and its output before and after. **Fix:** ... **Test:** ... **Also at risk:** ...

If the cause is not proven, call it the likely cause and say what would prove it.

## Safety rules for the agent

- Remove passwords, tokens and personal data from anything you quote or save.
- Reproduce on a test system. Ask before touching production, even to read.
- Never delete data, lock files or caches to "see if it helps" without asking.
