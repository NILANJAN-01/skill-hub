---
name: git-working-with-remotes
description: "Manage git remotes: add, show, fetch, pull, push, rename, remove. Use when you need to add or change a remote URL."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Working with Remotes"
  category: git-collaboration
  source: "Pro Git, 2nd edition"
  pages: "56-61"
---

# Working with Remotes

## See

```bash
git remote -v
git remote show origin
git remote get-url origin
git ls-remote --heads origin
```

## Add, rename, remove

```bash
git remote add backup2 ../backup.git
git fetch backup2
git remote rename backup2 mirror
git remote set-url mirror ../backup.git
git remote remove mirror
git remote
```

## Get changes

```bash
git fetch origin
git fetch --all --prune
git log --oneline HEAD..@{u}
git pull --ff-only
```

| Command | Effect |
|---|---|
| `git fetch` | download only |
| `git pull --ff-only` | update only if no local commits diverge |
| `git pull --rebase` | replay local commits on top |
| `git pull --no-rebase` | merge |

## Send

```bash
git push origin main
git push -u origin merged-branch
git push origin v1.0
```

## Rules and fixes

- Pushing publishes: check `git log @{u}..` and the target first. Ask before any force push; use `--force-with-lease`.
- `rejected ... fetch first`: `git pull --rebase`, then push.
- `Need to specify how to reconcile divergent branches`: choose `--rebase`, `--no-rebase` or `--ff-only`.
- `remote X already exists`: use `set-url`.
- `does not appear to be a git repository`: check `git remote -v`.

## Related skills

- `git-remote-branches` - Remote Branches
- `git-the-refspec` - The Refspec
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project
- `git-branch-management` - Branch Management

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 56-61, CC BY-NC-SA 3.0._
