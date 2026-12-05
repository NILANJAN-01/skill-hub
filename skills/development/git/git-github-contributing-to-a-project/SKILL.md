---
name: git-github-contributing-to-a-project
description: "Contribute on GitHub: fork, branch, pull request, sync with upstream. Use when you need to open or update a pull request or sync a fork."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Contributing to a Project"
  category: git-collaboration
  source: "Pro Git, 2nd edition"
  pages: "177-197"
---

# Contributing to a Project

Fork, branch, pull request, keep in sync. `gh` commands need the GitHub CLI and a signed-in user.

## Fork and clone

```sh
gh repo fork OWNER/REPO --clone
cd REPO && git remote -v          # origin = your fork, upstream = original
```

By hand: fork in the web page, then `git clone` your fork and `git remote add upstream https://github.com/OWNER/REPO.git`.

## Branch and open a pull request

```bash
git switch -c fix-typo origin/main
echo "fix" >> README.md
git commit -am "Fix typo in readme"
git push -u origin fix-typo
```

```sh
gh pr create --fill --base main
gh pr status
gh pr checks --watch
```

More commits pushed to the same branch update the pull request.

## Stay in sync

```bash
git remote add upstream ../origin.git
git fetch upstream
git switch main
git merge --ff-only upstream/main
git push origin main
git switch feature
git rebase upstream/main
git push --force-with-lease origin feature
```

## Review someone's pull request

```sh
gh pr checkout 123
git fetch upstream pull/123/head:pr-123
gh pr review 123 --comment --body "..."
```

## Safety rules

- Creating pull requests, comments and pushes are public: show the user the text and branch first.
- Never plain `--force`; never push secrets (forks are public).
- Read the repository's contributing guide and PR template.

## Fixes

- `fatal: Not possible to fast-forward`: your main has own commits; move them to a branch.
- Conflicts shown on the PR: merge or rebase `upstream/main`, resolve, push.
- Wrong base branch: `gh pr edit --base BRANCH`.

## Related skills

- `git-github-maintaining-a-project` - Maintaining a Project
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project
- `git-distributed-git-maintaining-a-project` - Maintaining a Project
- `git-scripting-github` - Scripting GitHub

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 177-197, CC BY-NC-SA 3.0._
