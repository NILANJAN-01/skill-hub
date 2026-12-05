---
name: git-stashing-and-cleaning
description: "Shelve work with git stash and remove untracked files with git clean. Use when you need to switch branches with uncommitted changes."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Stashing and Cleaning"
  category: git-power-tools
  source: "Pro Git, 2nd edition"
  pages: "236-242"
---

# Stashing and Cleaning

## Stash

```bash
echo "wip" >> app.py
echo "new" > new.txt
git stash push -u -m "login work"
git stash list
git stash show -p 'stash@{0}'
git stash pop
git status -s
```

| Command | Effect |
|---|---|
| `git stash push -m MSG` | save tracked changes |
| `-u` / `-a` | also untracked / also ignored files |
| `--keep-index` / `--staged` | leave staged in place / stash only staged |
| `git stash push -- PATH` | only those paths |
| `git stash apply` / `pop` | restore, keep / drop entry |
| `git stash drop` / `clear` | delete one / all |

```bash
echo "wip" >> app.py
git add app.py
git stash push -m wip
git stash apply --index
git stash branch from-stash 2>/dev/null || { git commit -qm wip && git stash branch from-stash; }
git stash list
```

## Clean untracked files

Always dry-run first.

```bash
echo "junk" > junk.txt
mkdir -p build tmpdir && echo o > build/o.log && echo t > tmpdir/t.txt
git clean -nd
git clean -ndX
git clean -fd
git status -s --ignored
```

`-d` directories, `-X` only ignored files, `-x` ignored too, `-i` interactive.

## Safety rules

- `clean -f`, `stash drop` and `stash clear` lose work: show the `-n` or `list` output and ask.
- `clean -x` also deletes `.env` files and local settings.

## Fixes

- `stash pop` conflicts: the entry is kept; resolve, `git add`, then `git stash drop`.
- `would be overwritten`: `git stash branch NAME` applies it on its original commit.
- Dropped by mistake: `git fsck --unreachable | grep commit`, then `git stash apply HASH`.
- Nested repository not removed: `git clean -ffd`, after checking what it is.

## Related skills

- `git-recording-changes-to-the-repository` - Recording Changes to the Repository
- `git-basic-branching-and-merging` - Basic Branching and Merging
- `git-interactive-staging` - Interactive Staging
- `git-advanced-merging` - Advanced Merging

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 236-242, CC BY-NC-SA 3.0._
