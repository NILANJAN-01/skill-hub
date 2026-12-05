---
name: git-branch-management
description: "List, rename and delete git branches; find merged or unmerged ones; rename master to main. Use when you need to clean up branches."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Branch Management"
  category: git-branching
  source: "Pro Git, 2nd edition"
  pages: "85-88"
---

# Branch Management

## List

```bash
git branch
git branch -vv
git branch --all
git branch --merged main
git branch --no-merged main
git branch --sort=-committerdate --format='%(committerdate:short) %(refname:short)'
git branch --contains v1.0
```

## Create, rename, delete

```bash
git branch new-idea
git branch -m old-name better-name
git branch -d merged-branch
git branch -D topic
```

## Delete on the remote

```bash
git push origin --delete topic
git fetch --prune
git branch -r
```

## Clean up merged branches

List first, show the user, then delete:

```bash
git branch --merged main --format='%(refname:short)' | grep -vxE 'main|master|develop'
git branch --merged main --format='%(refname:short)' | grep -vxE 'main|master|develop' | xargs -r git branch -d
```

## Rename master to main

```bash
git branch -m main trunk
git push -u origin trunk
git remote set-head origin trunk
```

Then change the default branch in the hosting service, update CI and docs, and only then delete the old remote branch. Others run:

```sh
git fetch --prune
git branch -m main trunk
git branch -u origin/trunk trunk
git remote set-head origin -a
```

## Safety rules

- Deleting or renaming a shared branch affects everyone: ask first.
- `-D` and `push --delete` can lose commits. Note the hash shown (`git branch -v`) so it can be restored with `git branch NAME HASH`.

## Fixes

- `the branch 'X' is not fully merged`: check `git log main..X` before using `-D`. After a squash merge this warning is expected.
- `Cannot delete branch checked out at`: switch away, or remove that worktree.
- `remote ref does not exist`: already deleted; `git fetch --prune`.

## Related skills

- `git-remote-branches` - Remote Branches
- `git-working-with-remotes` - Working with Remotes
- `git-basic-branching-and-merging` - Basic Branching and Merging
- `git-branches-in-a-nutshell` - Branches in a Nutshell

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 85-88, CC BY-NC-SA 3.0._
