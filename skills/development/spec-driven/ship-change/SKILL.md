---
name: ship-change
description: "Take a finished change to a safe release: final checks, clean commits, a pull request a reviewer can follow, release notes, rollout and a tested way back. Use when opening a PR or merge request, writing a PR description or release notes, preparing a release, or asking if something is ready to ship."
license: MIT
compatibility: Needs git. Works with any agent, host and language.
metadata:
  title: "Ship a change: PR, release and rollback"
  category: spec-driven-tools
---

# Ship a change

**The failure this prevents:** a pull request nobody can review, and a release nobody can undo.

## When to use

- The work is done and tested, and needs to reach others.

## When NOT to use

- The change has not been reviewed yet: `change-review` first.
- Git trouble such as conflicts or history clean-up: `git-branching`, `git-power-tools`.

## Procedure

1. **Check it is really done.** Run the full tests and lint now, on the current code. Compare with the spec's criteria. Report anything skipped or failing; never describe it as passing.
2. **Read your own diff** line by line. Remove debug output, commented-out code, stray files, unrelated edits and secrets.
3. **Size it.** If a reviewer needs more than about 30 minutes, offer to split it: refactoring first, behaviour second.
4. **Commit with a reason.** The subject says what changes for a user or caller; the body says why. Follow the project's format. Add requirement or ticket IDs.
5. **Write the pull request** for someone who was not there:
   ```markdown
   ## Why
   One or two sentences: the problem, with a link to the spec or ticket.
   ## What changes
   Behaviour first, then the approach in a few lines.
   ## Start reading here
   The one or two files that matter, and any decision you want challenged.
   ## Proof
   Commands run and their result. A screenshot for anything visible.
   ## Risk and way back
   What could go wrong, how you would notice, how to undo it.
   ```
6. **Plan the way back before the way forward.** Can the old version run against the new data? If not, split the release: add, migrate, remove. Anything that cannot be undone needs the user's explicit approval.
7. **Release in steps** when the project allows it: a flag, a small share of users or one vehicle or site, then everyone. Name the number you will watch and the value that means stop.
8. **After release,** check that number, then close the ticket, update the changelog and delete the flag later.

**Finished when:** the change is merged or released by a person, someone knows what to watch, and the way back is written down.

## Safety rules for the agent

- **Push, open a PR, tag, publish or deploy only when the user asked for that step.** Preparing the text is always fine.
- Never force-push a shared branch, skip hooks or merge past failing checks.
- Never put secrets, customer data or internal links in a public PR.

## Release notes

Write for the person who upgrades: what is new for them, what they must do, what might break. Skip internal refactors. One line each.
