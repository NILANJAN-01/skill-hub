---
name: git-rewriting-history
description: "Amend, squash, reorder or drop commits; remove a file or secret from all history. Use when you need to edit past commits."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Rewriting History"
  category: git-power-tools
  source: "Pro Git, 2nd edition"
  pages: "249-257"
---

# Rewriting History

Change existing commits. Every changed commit gets a new hash.

## Safety rules

- First: `git branch backup`.
- Do not rewrite pushed, shared commits without the user's agreement; then push with `--force-with-lease`.
- Undo: `git reset --hard backup` (or `ORIG_HEAD`), after confirming.

## Last commit

```bash
git commit --amend -m "Better message"
git commit --amend --no-edit --reset-author
```

## Interactive rebase

In a terminal: `git rebase -i HEAD~3`, then mark each line `pick`, `reword`, `edit`, `squash`, `fixup` or `drop`, or reorder lines.

Without an editor (agents, scripts), use fixup commits with autosquash:

```bash
git branch backup
echo "fix" >> src/main.c
git add src/main.c
git commit --fixup "$(git log -1 --format=%h -- src/main.c)"
GIT_SEQUENCE_EDITOR=true git rebase -i --autosquash HEAD~4
git log --oneline -5
```

## Split the last commit

```bash
git reset HEAD~1
git status -s
git add README.md
git commit -m "First part"
```

## Remove a file or secret from all history

Rotate any leaked secret first. Use [git-filter-repo](https://github.com/newren/git-filter-repo) (separate install), on a fresh clone:

```sh
git filter-repo --invert-paths --path secrets.env
git filter-repo --replace-text ../replacements.txt
git filter-repo --mailmap ../mailmap
```

`git filter-branch` is deprecated: slow and easy to get wrong.

## Fixes

- Rebase stopped: resolve, `git add`, `git rebase --continue`; or `git rebase --abort`.
- `fatal: invalid upstream 'HEAD~N'`: fewer commits than N; use `git rebase -i --root`.
- Old commits still reachable after cleanup: other clones, tags and forks keep them.

## Related skills

- `git-rebasing` - Rebasing
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project
- `git-recording-changes-to-the-repository` - Recording Changes to the Repository
- `git-as-a-client` - Git as a Client

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 249-257, CC BY-NC-SA 3.0._
