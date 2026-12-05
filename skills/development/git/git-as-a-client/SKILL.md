---
name: git-as-a-client
description: "Use git against a Subversion, Mercurial or Perforce server (git svn, git p4). Use when the team repo is not git."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git as a Client"
  category: git-integrations
  source: "Pro Git, 2nd edition"
  pages: "373-405"
---

# Git as a Client

Work against a Subversion, Mercurial or Perforce server with git locally.

## Subversion (`git svn`, needs the svn bindings)

```sh
git svn clone --stdlayout --authors-file=authors.txt https://svn.example.com/project
git svn rebase          # get new revisions
git svn dcommit         # send local commits, one revision each
git svn branch NAME
git svn log --limit 5
git svn info
```

## Mercurial

Needs [git-remote-hg](https://github.com/felipec/git-remote-hg) on PATH:

```sh
git clone hg::https://hg.example.com/repo
git pull --rebase && git push
```

## Perforce (`git p4`, needs `p4` and Python)

```sh
export P4PORT=server:1666 P4USER=name
git p4 clone //depot/project@all
git p4 rebase
git p4 submit --dry-run
git p4 submit
```

## Rules

- Keep history linear: rebase, never merge, before `dcommit` or `p4 submit`; the other system cannot represent git merges.
- Never rewrite commits that were already sent.
- `dcommit` and `submit` publish to the server: run the dry run (`git svn dcommit --dry-run`) and ask first.
- The user supplies credentials.

## Fixes

- `Can't locate SVN/Core.pm`: install the Subversion Perl bindings (`git-svn` package).
- `Author: x not defined in authors file`: add `x = Full Name <mail>`.
- `Transaction is out of date`: `git svn rebase`, then `dcommit`.
- `git: 'p4' is not a git command`: this git build lacks it; use the official packages.

## Related skills

- `git-migrating-to-git` - Migrating to Git
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project
- `git-advanced-merging` - Advanced Merging
- `git-branches-in-a-nutshell` - Branches in a Nutshell

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 373-405, CC BY-NC-SA 3.0._
