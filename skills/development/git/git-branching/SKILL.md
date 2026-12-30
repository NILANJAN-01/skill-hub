---
name: git-branching
description: "Git branches: create, switch, merge, rebase, delete and track branches, and fix merge or rebase conflicts (abort, ours/theirs, rerere). Use when merging, rebasing onto main, resolving conflicts, or when a branch has diverged or a push is rejected."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git: branches, merging and conflicts"
  category: git-branching
  source: "Pro Git, 2nd edition"
---

# Git: branches, merging and conflicts

Each topic below has a short guide with tested commands, safety rules and fixes. Read the one that matches the task, not all of them.

## Procedure

1. **Look before acting.** Run the read-only commands below and note the current branch, uncommitted work and whether the commits involved are already pushed.
2. **Pick one topic** from the table and read its `guide.md`. The `playbook.md`, `procedures.md` and `source-text.md` files beside it hold longer book material; open them only when the guide is not enough.
3. **Run the commands one step at a time** and check `git status` after each.
4. **Finish by showing the result**: `git status -sb` and the relevant part of `git log`.

```bash
git branch -vv
git switch feature
git switch main
git merge --no-edit feature
git branch --merged
git log --oneline --graph --all -10
```

## Topics

| What it covers | Guide |
|---|---|
| Explain git branches, HEAD and commits as snapshots. Use when asked what a branch or HEAD is, or what detached HEAD means. | [branches-in-a-nutshell](references/branches-in-a-nutshell/guide.md) |
| Create, switch, merge and delete a branch and resolve a basic conflict. Use when handling branch or merge tasks or CONFLICT (content). | [basic-branching-and-merging](references/basic-branching-and-merging/guide.md) |
| List, rename and delete git branches; find merged or unmerged ones; rename master to main. Use when you need to clean up branches. | [branch-management](references/branch-management/guide.md) |
| Push branches, track upstreams, fetch vs pull, delete remote branches. Use when handling origin/<branch> tasks. | [remote-branches](references/remote-branches/guide.md) |
| Rebase a branch (git rebase, --onto), rebase vs merge, fix pushed rebases. Use when handling rebasing or a linear history. | [rebasing](references/rebasing/guide.md) |
| Fix hard git merge conflicts: abort, redo, ours/theirs, undo a merge. Use when a merge has conflicts or went wrong. | [advanced-merging](references/advanced-merging/guide.md) |
| Reuse recorded merge conflict resolutions with git rerere. Use when resolving the same conflict repeatedly. | [rerere](references/rerere/guide.md) |

## Safety rules

- Ask before anything that discards work or rewrites shared history: `reset --hard`, `clean -f`, `restore FILE`, `branch -D`, `push --force`, and rebasing or amending pushed commits.
- Before a risky step, keep a way back: `git branch backup/NAME`.
- Prefer `git push --force-with-lease` to `--force`, and `git revert` for commits others already have.
- Never print or commit credentials, private keys or tokens.
