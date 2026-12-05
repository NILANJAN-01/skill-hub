---
name: git-remote-branches
description: "Push branches, track upstreams, fetch vs pull, delete remote branches. Use when handling origin/<branch> tasks."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Remote Branches"
  category: git-branching
  source: "Pro Git, 2nd edition"
  pages: "91-101"
---

# Remote Branches

`origin/NAME` is your last-seen copy of a remote branch; `git fetch` updates it.

## Fetch and compare

```bash
git fetch origin
git branch -r
git branch -vv
git log --oneline HEAD..origin/main
git log --oneline origin/main..HEAD
git remote show origin
```

## Work on a remote branch

```bash
git branch -D feature
git switch feature
git branch -vv
```

Explicit forms: `git switch -c NAME --track origin/NAME`, or change the upstream with `git branch -u origin/NAME`.

## Push

```bash
git switch -c serverfix
echo "s" > s.txt
git add s.txt
git commit -m "Server fix"
git push -u origin serverfix
git push origin serverfix:other-name
git push origin --delete other-name
git fetch --prune
```

## Fetch or pull

- `git fetch`: downloads only; safe at any time.
- `git pull`: fetch plus merge. `git pull --rebase` replays your commits; `git pull --ff-only` refuses to merge.

## Safety rules

- Ask before deleting a remote branch or force pushing.
- Use `git push --force-with-lease` if history was rewritten.

## Fixes

- `rejected (non-fast-forward)` or `fetch first`: `git pull --rebase`, resolve, push.
- `no upstream branch`: `git push -u origin HEAD`.
- Deleted branches still listed: `git fetch --prune`, or `git config fetch.prune true`.
- Branch not found after fetch: check `git ls-remote --heads origin`; a single-branch clone needs `git remote set-branches origin '*'`.
- Password asked every time: see `git-credential-storage`.

## Related skills

- `git-working-with-remotes` - Working with Remotes
- `git-the-refspec` - The Refspec
- `git-branch-management` - Branch Management
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 91-101, CC BY-NC-SA 3.0._
