---
name: git-maintenance-and-data-recovery
description: "Recover lost commits (reflog, fsck) and shrink a repository (gc, large files). Use when you are after reset --hard or for a huge .git."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Maintenance and Data Recovery"
  category: git-internals
  source: "Pro Git, 2nd edition"
  pages: "446-453"
---

# Maintenance and Data Recovery

## Recover lost commits

```bash
git branch backup
git reset --hard HEAD~2
git reflog -5
git branch rescued 'HEAD@{1}'
git log --oneline -3 rescued
```

A deleted branch:

```bash
git branch -D topic
git reflog --all | head
git fsck --lost-found --no-reflogs
```

Then `git show HASH` and `git branch NAME HASH`.

## Maintain

```bash
git count-objects -vH
git gc
git fsck --full
git maintenance run --auto
```

`git maintenance start` schedules background upkeep (changes the system scheduler: ask).

## Find what makes the repository big

```bash
git gc -q
git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | awk '$1=="blob"' | sort -k3 -nr | head -10
git log --all --oneline -- src/main.c
```

To remove a big file from history use `git filter-repo --invert-paths --path FILE` (see `git-rewriting-history`), then:

```sh
git reflog expire --expire=now --all
git gc --prune=now --aggressive
git push --force-with-lease --all
```

## Safety rules

- Recover first, clean later: `gc --prune=now` and `reflog expire` destroy the safety net. Ask before either.
- Copy the whole folder before repairing a corrupt repository.

## Fixes

- `object file ... is empty` or `loose object is corrupt`: move the bad file aside, `git fetch` from a good remote, then `git fsck`.
- Nothing in the reflog: reflogs are local and expire (90 days by default); look in other clones.
- `gc` is already running: wait; remove `.git/gc.pid` only if no git process exists.

## Related skills

- `git-references` - Git References
- `git-packfiles` - Packfiles
- `git-migrating-to-git` - Migrating to Git
- `git-objects` - Git Objects

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 446-453, CC BY-NC-SA 3.0._
