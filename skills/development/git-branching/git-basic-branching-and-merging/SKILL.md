---
name: git-basic-branching-and-merging
description: "Create, switch, merge and delete a branch and resolve a basic conflict. Use when handling branch or merge tasks or CONFLICT (content)."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Basic Branching and Merging"
  category: git-branching
  source: "Pro Git, 2nd edition"
  pages: "76-85"
---

# Basic Branching and Merging

## Branch, work, merge, delete

```bash
git switch -c fix-login
echo "fixed" > login.txt
git add login.txt
git commit -m "Fix login"
git switch main
git merge fix-login
git branch -d fix-login
```

`Fast-forward` means main simply moved. If both sides advanced, git makes a merge commit:

```bash
git merge --no-edit feature
git log --oneline --graph -6
```

## Resolve a conflict

```bash
git merge topic    # conflicts
git status
grep -n '^[<=>]' README.md
printf '# Demo\n\nHello from main and topic\n' > README.md
git add README.md
git commit --no-edit
```

Between `<<<<<<<` and `=======` is the current branch; between `=======` and `>>>>>>>` is the incoming one. Edit to the wanted result and remove all three marker lines.

## Switching with uncommitted work

```bash
echo "wip" >> app.py
git stash push -m wip
git switch feature
git switch main
git stash pop
```

## Safety rules

- `git status` first; merge with a clean tree.
- `git branch -d` refuses to delete unmerged work. Use `-D` only after the user agrees.

## Fixes

- `Your local changes ... would be overwritten`: commit or stash them.
- Give up on a merge: `git merge --abort`.
- `not something we can merge`: wrong name, or fetch first and use `origin/NAME`.
- Merged into the wrong branch (not pushed): `git reset --hard ORIG_HEAD`, after confirming.
- Harder cases: `git-advanced-merging`.

## Related skills

- `git-advanced-merging` - Advanced Merging
- `git-branches-in-a-nutshell` - Branches in a Nutshell
- `git-rebasing` - Rebasing
- `git-remote-branches` - Remote Branches

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 76-85, CC BY-NC-SA 3.0._
