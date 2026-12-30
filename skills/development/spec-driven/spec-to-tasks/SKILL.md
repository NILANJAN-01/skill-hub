---
name: spec-to-tasks
description: "Break an approved spec or feature into small ordered tasks, each a working end-to-end slice with its own proof, and check that every requirement is covered. Use when turning a spec, PRD or plan into tasks, tickets or user stories, or when a feature is too big for one session."
license: MIT
compatibility: Needs Python 3.8+ and the spec-writing skill next to it for the check script. Works with any agent and language.
metadata:
  title: "Spec to tasks: small slices with proof"
  category: spec-driven-tools
  requires: spec-writing
---

# Spec to tasks

**The failure this prevents:** a plan split by layer (database, then API, then screens) where nothing works until the last task, and mistakes in the first one surface weeks later.

## When to use

- An approved spec needs a build order, or tickets for a team.
- A feature is too large for one agent session.

## When NOT to use

- No agreed requirements yet: `clarify-requirements` or `spec-writing`.
- The whole change fits in one sitting: go to `spec-implement`.

## Procedure

1. **Read the spec and the code it touches.** Note what exists already, so no task rebuilds it.
2. **Find the first slice:** the thinnest path that goes through every layer and does one real thing. It proves the design early. Build risky or unknown parts first, not last.
3. **Cut the rest into slices.** A good slice:
   - can be shown to someone, or checked by one command;
   - leaves the main branch working if you stop after it;
   - fits in one agent session, with room to read the code (if you need "and" twice in the title, split it);
   - names the requirement IDs it completes.
4. **Pull out what blocks others:** a shared interface or data format gets its own early task, so later tasks can run in parallel without touching the same files.
5. **Write `tasks.md` next to the spec:**
   ```markdown
   # Tasks: Transfer limit

   - [ ] T1: Reject one transfer over a fixed limit, end to end (REQ-001)
     - Done when: `pytest tests/test_limit.py` passes
   - [ ] T2: Show the amount left in the message (REQ-002)
     - Done when: `pytest tests/test_message.py` passes
     - Depends: T1
   ```
   "Done when" is a command or something a person can see. "Code complete" is neither.
6. **Check coverage and order** (the script is in the `spec-writing` skill, installed beside this one):
   ```bash
   python ../spec-writing/scripts/spec.py tasks docs/specs/<name>/tasks.md --spec docs/specs/<name>/spec.md
   ```
   Use the script's full path. It fails when a must requirement has no task, a task has no proof, or tasks depend on each other in a loop. It also prints which tasks can start now.
7. **Show the user the order and the reason for it.** Create tickets in their tracker only if they ask.

**Finished when:** the check passes and the user agrees with the first slice.

## Changes that break everything at once

Renaming a widely used column or type does not fit in slices. Do it in three: **add** the new form beside the old, **move** callers over in batches, **remove** the old form. Each batch is a task and everything works in between.

## Warning signs

| Sign | Fix |
|---|---|
| Tasks named after layers or files | Name them after what a user or caller can now do |
| "Write tests" as the last task | Each task carries its own test |
| Everything depends on everything | The shared interface is missing its own task |
| More than about 12 tasks | The spec holds two features; split it |
