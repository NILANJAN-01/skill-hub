---
name: git-interactive-staging
description: "Stage part of a file with git add -p or git add -i. Use when you need to commit only some changes or split a commit."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Interactive Staging"
  category: git-power-tools
  source: "Pro Git, 2nd edition"
  pages: "232-236"
---

# Interactive Staging

Stage only part of your changes, so each commit does one thing.

## Hunk by hand

These prompt for answers, so run them in a terminal:

```sh
git add -p              # choose hunks to stage
git restore -p          # choose hunks to discard
git restore --staged -p # choose hunks to unstage
git stash push -p       # choose hunks to stash
git add -i              # menu: status, update, revert, patch
```

| Key | Meaning |
|---|---|
| `y` / `n` | take / skip this hunk |
| `s` | split into smaller hunks |
| `e` | edit the hunk by hand |
| `a` / `d` | take / skip the rest of this file |
| `q` / `?` | quit / help |

## Without a terminal (agents, scripts)

Answer on standard input, or apply a patch to the index:

```bash
printf 'line a\n' >> app.py
printf 'y\n' | git add -p app.py
git diff --staged --stat
git restore --staged app.py
git diff app.py > ../change.patch
git apply --cached --check ../change.patch
git apply --cached ../change.patch
git diff --staged
```

To stage some hunks only: delete the unwanted `@@` blocks from the patch file, then `git apply --cached --recount`.

## New files

```bash
echo "new" > new.txt
git add -N new.txt
git diff
```

`-N` records the intent, so the new file shows in `git diff` and `add -p`.

## Rules and fixes

- Check `git diff --staged` before committing, and test the staged state alone with `git stash push --keep-index`.
- `restore -p` discards for good: ask first.
- `No changes` from `add -p`: the file is untracked (use `-N`) or already staged.
- `patch does not apply`: the index changed since the patch was made; regenerate it.

## Related skills

- `git-recording-changes-to-the-repository` - Recording Changes to the Repository
- `git-undoing-things` - Undoing Things
- `git-basic-snapshotting` - Basic Snapshotting
- `git-stashing-and-cleaning` - Stashing and Cleaning

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 232-236, CC BY-NC-SA 3.0._
