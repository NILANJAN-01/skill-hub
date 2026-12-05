---
name: git-the-refspec
description: "Git refspecs: custom fetch and push mappings (+src:dst). Use when editing remote.<name>.fetch or mapping refs."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "The Refspec"
  category: git-internals
  source: "Pro Git, 2nd edition"
  pages: "438-441"
---

# The Refspec

A refspec maps refs between repositories: `[+]SOURCE:DESTINATION`. `+` allows non-fast-forward updates.

## Fetch

```bash
git config --get-all remote.origin.fetch
git fetch origin main:refs/remotes/origin/copy
git fetch origin +topic:refs/heads/topic-copy
git config --add remote.origin.fetch '+refs/tags/*:refs/remotes/origin/tags/*'
git fetch -q origin
git for-each-ref refs/remotes/origin/tags
git fetch origin 'refs/heads/*:refs/remotes/mirror/*' '^refs/heads/topic'
```

A leading `^` excludes (git 2.29 or later).

## Push

```bash
git push origin main:refs/heads/review
git push origin feature:other-name
git push origin :other-name
git push origin refs/tags/v1.0
git ls-remote origin
```

An empty source (`:name`) **deletes** the remote ref.

## Hosting refs

Pull and merge requests are readable as refs:

```sh
git fetch origin pull/123/head:pr-123               # GitHub
git fetch origin merge-requests/123/head:mr-123     # GitLab
```

## Safety rules

- Show the user any push with `+`, `--force`, `--mirror`, `--prune` or an empty source before running it.

## Fixes

- `src refspec X does not match any`: the local ref does not exist, or there are no commits yet.
- `refusing to fetch into branch ... checked out`: fetch into another name.
- Only one branch arrives: the clone was single-branch; `git remote set-branches origin '*'`.

## Related skills

- `git-remote-branches` - Remote Branches
- `git-working-with-remotes` - Working with Remotes
- `git-references` - Git References
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 438-441, CC BY-NC-SA 3.0._
