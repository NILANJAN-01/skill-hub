---
name: git-rebasing
description: "Rebase a branch (git rebase, --onto), rebase vs merge, fix pushed rebases. Use when handling rebasing or a linear history."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Rebasing"
  category: git-branching
  source: "Pro Git, 2nd edition"
  pages: "101-110"
---

# Rebasing

Rebase replays your commits on a new base, giving straight history and **new commit hashes**.

## Basic rebase

```bash
git switch feature
git rebase main
git log --oneline --graph -5
git switch main
git merge --ff-only feature
```

## Move part of a branch

```bash
git switch -c client feature
echo "c" > c.txt
git add c.txt
git commit -m "Client work"
git rebase --onto main feature client
git log --oneline main..client
```

## Conflicts

```bash
git switch topic
git rebase main    # conflicts
git status
printf '# Demo\n\nHello\n' > README.md
git add README.md
git rebase --continue
```

`git rebase --abort` returns to the start; `--skip` drops the current commit. During a rebase "ours" is the base and "theirs" is your commit.

## Useful options

| Option | Effect |
|---|---|
| `-i` | reorder, squash, reword (see `git-rewriting-history`) |
| `--autostash` | stash and restore local edits |
| `--update-refs` | move stacked branches too |
| `--rebase-merges` | keep merge commits |

## Safety rules

- Never rebase commits others have built on without agreement.
- Make a backup first: `git branch backup`. Undo a finished rebase with `git reset --hard ORIG_HEAD`.
- Push a rebased branch with `git push --force-with-lease`, never plain `--force`.

## Fixes

- Someone force-pushed your upstream: `git pull --rebase`.
- Same conflict on every commit: squash first, or enable `git-rerere`.
- `cannot rebase: You have unstaged changes`: commit, stash or `--autostash`.

## Related skills

- `git-rewriting-history` - Rewriting History
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project
- `git-distributed-git-maintaining-a-project` - Maintaining a Project
- `git-advanced-merging` - Advanced Merging

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 101-110, CC BY-NC-SA 3.0._
