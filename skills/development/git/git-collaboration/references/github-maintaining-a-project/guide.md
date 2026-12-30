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

- [github-contributing-to-a-project](../github-contributing-to-a-project/guide.md) - Contributing to a Project
- [distributed-git-maintaining-a-project](../distributed-git-maintaining-a-project/guide.md) - Maintaining a Project
- [distributed-git-contributing-to-a-project](../distributed-git-contributing-to-a-project/guide.md) - Contributing to a Project
- [scripting-github](../scripting-github/guide.md) - Scripting GitHub

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 197-211, CC BY-NC-SA 3.0._
