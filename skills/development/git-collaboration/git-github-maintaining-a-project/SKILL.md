---
name: git-github-maintaining-a-project
description: "Maintain a GitHub repo: collaborators, merging pull requests, notifications, README. Use when administering a GitHub project."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Maintaining a Project"
  category: git-collaboration
  source: "Pro Git, 2nd edition"
  pages: "197-211"
---

# Maintaining a Project

Administer a GitHub repository. Commands use the GitHub CLI (`gh`) with a signed-in user.

## Set up

```sh
gh repo create OWNER/NAME --private --source=. --push
gh repo edit --default-branch main --delete-branch-on-merge
gh repo view --web
```

Add `README.md`, `LICENSE`, `CONTRIBUTING.md` and `.github/PULL_REQUEST_TEMPLATE.md`. Collaborators: Settings, Collaborators.

## Triage

```sh
gh issue list --limit 20
gh pr list
gh pr view 123 --comments
gh pr diff 123
gh pr checkout 123
```

## Merge

```sh
gh pr merge 123 --squash --delete-branch     # or --merge, --rebase
```

Fetch pull request refs in plain git:

```sh
git config --add remote.origin.fetch '+refs/pull/*/head:refs/remotes/origin/pr/*'
git fetch origin
git switch -c pr-123 origin/pr/123
```

## Protect and release

- Settings, Rules: require reviews and passing checks on `main`; block force pushes.

```sh
gh release create v1.1 --generate-notes
gh api notifications --jq '.[].subject.title'
```

## Safety rules

- Merging, releasing, changing visibility or permissions, and deleting anything need the user's explicit yes.
- Read workflow changes in a contributed PR before approving its CI run.
- Never paste tokens into commands, files or comments.

## Fixes

- `gh: command not found`: install it, then `gh auth login` (the user does this).
- `HTTP 403` or `Resource not accessible`: missing permission or token scope.
- `Pull request is not mergeable`: conflicts or required checks; `gh pr checks 123`.

## Related skills

- `git-github-contributing-to-a-project` - Contributing to a Project
- `git-distributed-git-maintaining-a-project` - Maintaining a Project
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project
- `git-scripting-github` - Scripting GitHub

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 197-211, CC BY-NC-SA 3.0._
