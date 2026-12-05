---
name: git-advanced-merging
description: "Fix hard git merge conflicts: abort, redo, ours/theirs, undo a merge. Use when a merge has conflicts or went wrong."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Advanced Merging"
  category: git-branching
  source: "Pro Git, 2nd edition"
  pages: "277-294"
---

# Advanced Merging

For conflicts that a normal edit-and-commit does not solve. The sample branch `topic` conflicts with `main` in `README.md`.

## First: look, or get out

```bash
git merge topic    # conflicts
git status
git diff --name-only --diff-filter=U
git ls-files -u
git log --oneline --left-right --merge
git merge --abort
```

## Compare the three versions

Stage 1 is the common base, 2 is ours (current branch), 3 is theirs.

```bash
git merge topic    # conflicts
git show :1:README.md
git show :2:README.md
git show :3:README.md
git checkout --conflict=diff3 -- README.md
cat README.md
```

## Take one side

```bash
git merge topic    # conflicts
git checkout --theirs -- README.md
git add README.md
git commit --no-edit
```

| Goal | Command | Note |
|---|---|---|
| Prefer one side only in conflicting hunks | `git merge -X ours BRANCH` or `-X theirs` | other changes still merge |
| Record a merge but keep our content entirely | `git merge -s ours BRANCH` | discards all their changes |
| Whitespace-only conflicts | `git merge -X ignore-space-change BRANCH` | |
| Line-ending conflicts | `git merge -X renormalize BRANCH` | |
| Better markers always | `git config merge.conflictStyle zdiff3` | |

```bash
git merge -X theirs --no-edit topic
git log --oneline -3
```

## Undo a finished merge

```bash
git merge --no-edit feature
git reset --hard ORIG_HEAD
git merge --no-edit feature
git revert -m 1 --no-edit HEAD
```

`reset` only if the merge was not pushed; otherwise `revert -m 1`. After a revert, merging that branch again brings nothing: revert the revert first.

## Safety rules

- Commit or stash before merging; `merge --abort` may not restore uncommitted edits.
- Ask before `reset --hard`, `-s ours` or taking one side of a whole file.
- Before committing, check that no `<<<<<<<` markers remain: `git diff --check`.

## Fixes

- `refusing to merge unrelated histories`: only if intended, `--allow-unrelated-histories`.
- `You have not concluded your merge`: resolve and `git commit`, or `git merge --abort`.
- Resolved a file wrongly: `git checkout -m -- FILE` restores the markers.

## Related skills

- `git-basic-branching-and-merging` - Basic Branching and Merging
- `git-rerere` - Rerere
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project
- `git-rebasing` - Rebasing

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 277-294, CC BY-NC-SA 3.0._
