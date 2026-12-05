---
name: git-branches-in-a-nutshell
description: "'Explain git branches, HEAD and commits as snapshots. Use when asked what a branch or HEAD is, or what detached HEAD means.'"
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Branches in a Nutshell"
  category: git-branching
  source: "Pro Git, 2nd edition"
  pages: "69-76"
---

# Branches in a Nutshell

## The model

- A **commit** is a snapshot of all tracked files, plus author, message and parent commits.
- A **branch** is a movable name pointing to one commit. Creating it copies nothing.
- **HEAD** names the branch you are on. Committing moves that branch forward.
- A **tag** is a name that does not move.
- **Detached HEAD**: HEAD points at a commit, not a branch.

## See it

```bash
git log --oneline --graph --decorate --all
git rev-parse --abbrev-ref HEAD
git symbolic-ref HEAD
git rev-parse main feature
git cat-file -p HEAD
git for-each-ref --format='%(refname) %(objectname:short)' refs/heads
```

## Watch the pointers move

```bash
git switch -c testing
echo "t" > t.txt
git add t.txt
git commit -m "Commit on testing"
git log --oneline --decorate -2
git switch main
git log --oneline --decorate -1
```

## Detached HEAD

```bash
git switch --detach v1.0
git status
git switch -c from-v1
git switch main
```

Commits made while detached belong to no branch; create one before leaving.

## Fixes

- `You are in 'detached HEAD' state`: to keep work, `git switch -c NAME`; to leave, `git switch -`.
- Lost commits after leaving: `git reflog`, then `git branch rescue HASH`.
- `git switch` unknown: git older than 2.23; use `git checkout`.

## Related skills

- `git-basic-branching-and-merging` - Basic Branching and Merging
- `git-references` - Git References
- `git-reset-demystified` - Reset Demystified
- `git-objects` - Git Objects

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 69-76, CC BY-NC-SA 3.0._
