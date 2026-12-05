---
name: git-reset-demystified
description: "'Explain git reset --soft, --mixed, --hard and path reset versus checkout. Use when asked what reset does, or before moving a branch back.'"
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Reset Demystified"
  category: git-power-tools
  source: "Pro Git, 2nd edition"
  pages: "257-277"
---

# Reset Demystified

Git keeps three trees: **HEAD** (last commit), the **index** (staged) and the **working tree** (files).

| Command | Moves branch | Resets index | Resets files | Safe for edits? |
|---|---|---|---|---|
| `git reset --soft C` | yes | no | no | yes |
| `git reset [--mixed] C` | yes | yes | no | yes |
| `git reset --keep C` | yes | yes | only files that differ | aborts if edited |
| `git reset --hard C` | yes | yes | yes | **no** |
| `git reset C -- FILE` | no | that file | no | yes |
| `git switch BRANCH` | moves HEAD only | yes | yes | refuses to overwrite |

## Examples

Squash the last two commits:

```bash
git reset --soft HEAD~2
git status -s
git commit -m "One combined commit"
```

Unstage, then go back and recover:

```bash
echo "x" >> app.py
git add app.py
git reset -- app.py
git restore app.py
git reset --keep HEAD~1
git reflog -3
git reset --keep 'HEAD@{1}'
git log --oneline -1
```

## Safety rules

- Before `--hard`: `git status`, then `git stash push -u` or `git branch backup`. Ask the user.
- Do not move a shared branch back; use `git revert`.

## Fixes

- Lost commits: `git reflog`, then `git reset --keep HASH` or `git branch rescue HASH`.
- Lost uncommitted edits after `--hard`: git cannot restore them; check editor history. Staged files may appear in `git fsck --lost-found`.
- `Entry 'X' not uptodate. Cannot merge` with `--keep`: stash first.

## Related skills

- `git-branches-in-a-nutshell` - Branches in a Nutshell
- `git-advanced-merging` - Advanced Merging
- `git-undoing-things` - Undoing Things
- `git-recording-changes-to-the-repository` - Recording Changes to the Repository

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 257-277, CC BY-NC-SA 3.0._
