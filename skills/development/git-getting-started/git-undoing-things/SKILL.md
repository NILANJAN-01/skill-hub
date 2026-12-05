---
name: git-undoing-things
description: "Undo git mistakes: amend, unstage, discard changes (restore, reset). Use when committed too early or staged the wrong file."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Undoing Things"
  category: git-getting-started
  source: "Pro Git, 2nd edition"
  pages: "52-56"
---

# Undoing Things

Pick the undo by where the change is now. Check `git status` and `git log --oneline -5` first.

| Situation | Command | Loses work? |
|---|---|---|
| Staged by mistake | `git restore --staged FILE` | no |
| Unwanted edit in a file | `git restore FILE` | yes |
| Wrong message or missed file, last commit | `git commit --amend` | no |
| Undo last commit, keep changes staged | `git reset --soft HEAD~1` | no |
| Undo a pushed commit | `git revert COMMIT` | no |
| Throw away local commits and edits | `git reset --hard COMMIT` | yes |
| Get a file from another commit | `git restore --source=COMMIT FILE` | overwrites it |

## Examples

```bash
echo "oops" >> app.py
git add app.py
git restore --staged app.py
git restore app.py
git status -s
```

```bash
echo "forgot" > forgot.txt
git add forgot.txt
git commit --amend --no-edit
git reset --soft HEAD~1
git status -s
```

```bash
git revert --no-edit HEAD
git restore --source=HEAD~2 README.md
git diff --stat
```

## Safety rules

- Ask before anything in the "yes" rows. Save first: `git stash push -u` or `git branch backup`.
- Do not amend or reset commits that were pushed and shared; use `git revert`.

## Fixes

- Reset too far: `git reflog`, then `git reset --hard 'HEAD@{1}'` (committed work only).
- Reverting a merge commit needs the parent to keep: `git revert -m 1 MERGE`.
- Discarded uncommitted edits cannot be recovered by git; a file that was once `git add`ed may be found with `git fsck --lost-found`.

## Related skills

- `git-recording-changes-to-the-repository` - Recording Changes to the Repository
- `git-reset-demystified` - Reset Demystified
- `git-interactive-staging` - Interactive Staging
- `git-rewriting-history` - Rewriting History

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 52-56, CC BY-NC-SA 3.0._
