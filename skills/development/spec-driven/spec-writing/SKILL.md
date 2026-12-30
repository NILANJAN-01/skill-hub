---
name: spec-writing
description: "Write a short spec an AI agent can build from: numbered requirements with testable acceptance criteria, failure cases and constraints, plus a script that checks the spec and traces each requirement to its tests. Use when starting spec-driven development, writing requirements or a PRD, or proving that requirements are tested."
license: MIT
compatibility: Needs Python 3.8+ (standard library only) for scripts/spec.py. Works with any agent, language and domain.
metadata:
  title: "Spec writing: requirements an agent can build and test"
  category: spec-driven-tools
---

# Spec writing

**The failure this prevents:** the agent builds something plausible that nobody asked for, and no one can say which part is wrong because "right" was never written down.

A spec here is one file, usually one or two pages, that a person approves before code is written. Every requirement has an ID. Tasks, tests and commits carry that ID, so "is it done?" becomes a check, not an opinion.

`scripts/` is inside this skill's folder.

## When to use

- A new feature, service, screen or behaviour change that takes more than one sitting.
- Requirements exist as chat, a ticket or a document and need to become buildable.
- Someone must show which test covers which requirement (audit, safety, regulated work).

## When NOT to use

- The intent is still unclear: `clarify-requirements` first.
- A bug with a known expected behaviour: `bug-diagnosis`.
- A change you can describe completely in one sentence: just make it, with a test.

## Procedure

1. **Read before writing.** Look at the code, existing docs and earlier specs the change touches. Note facts with their file. Do not ask the user for anything you can look up.
2. **Create the file:**
   ```bash
   python scripts/spec.py new docs/specs/<name>/spec.md --title "<name>" --domain <domain>
   ```
   If the project already has a place for specs, use that.
3. **Fill it in**, in this order: problem, goals, non-goals, requirements, failure cases, constraints. Patterns and worked examples: [references/requirement-patterns.md](references/requirement-patterns.md).
   - One behaviour per requirement: `WHEN <trigger>, the system SHALL <observable result>`.
   - One example with real values per acceptance criterion: `Given ..., when ..., then ...`.
   - State behaviour, not design. "Uses Redis" is a design unless someone truly requires it.
   - Mark anything you assumed as an open question. **Never turn a guess into a requirement.**
4. **Add domain rules.** For automotive, Android platform, banking, web, desktop or test work, take the constraints that apply from the `domain-profiles` skill if it is installed.
5. **Check it:**
   ```bash
   python scripts/spec.py check docs/specs/<name>/spec.md
   ```
   Fix every error. Fix a warning or say why it stays.
6. **Get approval.** Show the user the requirements and open questions, not the whole file. Set `Status: approved` only after they say so.
7. **After the build, trace it:**
   ```bash
   python scripts/spec.py trace docs/specs/<name>/spec.md --tests tests --code src
   ```
   Tests name the ID in the test name or a comment (`test_REQ_001_1_rejects_over_limit`).

**Finished when:** `check` reports no errors, the user has approved, and no open question remains.

## Changing an approved spec

- Never reuse or renumber an ID. Delete a requirement by moving it to **Decisions** with the reason.
- Change the spec first, then the tests, then the code. If the code taught you the spec was wrong, say so and get the change approved.

## Common mistakes

| Mistake | Instead |
|---|---|
| "The system should be fast" | "WHEN a search is submitted, the system SHALL return the first page within 500 ms at the 95th percentile" |
| A criterion that repeats the requirement | A concrete case with input and output values |
| Only happy paths | At least one `IF ... THEN ...` for each thing that can fail: input, network, permission, storage, concurrency |
| A 20-page spec | Split it by user outcome; each part ships alone |
| Trusting a green trace | It shows a test *names* the requirement. Read the test to see that it would fail if the behaviour broke |

## Related skills

`clarify-requirements` before; `spec-to-tasks`, `spec-implement`, `test-strategy` and `change-review` after.
