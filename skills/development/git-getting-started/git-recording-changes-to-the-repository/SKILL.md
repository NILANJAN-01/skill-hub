---
name: git-recording-changes-to-the-repository
description: "Everyday git: status, add, .gitignore, diff, commit, rm, mv. Use when you need to stage, commit, ignore or rename files."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Recording Changes to the Repository"
  category: git-getting-started
  source: "Pro Git, 2nd edition"
  pages: "34-46"
---

# Recording Changes to the Repository

The daily loop: edit, check, stage, commit.

## Check state

```bash
echo "x" >> app.py
echo "y" > new.txt
git status
git status -sb
git diff
```

## Stage and commit

```bash
echo "x" >> app.py
git add app.py
git diff --staged
git commit -m "Explain why, not just what"
echo "z" >> app.py
git commit -am "Commit tracked changes without a separate add"
```

`commit -a` skips untracked files.

## Ignore files

Patterns in `.gitignore`: `*.log`, `build/`, `!keep.log` (re-include), `/TODO` (this folder only), `doc/**/*.pdf`.

```bash
echo "debug" > a.log
git check-ignore -v a.log
git status --ignored -s
```

Ignoring does nothing for files already tracked: `git rm --cached FILE`, then commit.

## Remove and rename

```bash
git rm src/main.c
git commit -m "Remove entry point"
git mv README.md NOTES.md
git status -s
git commit -m "Rename readme"
```

## Safety rules

- Run `git status` and `git diff --staged` before committing; never commit secrets or large build output.
- `git rm` deletes the file from disk too. `--cached` keeps it.

## Fixes

- Staged the wrong file: `git restore --staged FILE`.
- Edited after `git add`: add again, the index holds the older copy.
- Wrong message or missed file (not pushed): `git add FILE && git commit --amend`.
- A secret was committed: rotate it first, then see `git-rewriting-history`.

## Related skills

- `git-undoing-things` - Undoing Things
- `git-interactive-staging` - Interactive Staging
- `git-basic-snapshotting` - Basic Snapshotting
- `git-stashing-and-cleaning` - Stashing and Cleaning

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 34-46, CC BY-NC-SA 3.0._
