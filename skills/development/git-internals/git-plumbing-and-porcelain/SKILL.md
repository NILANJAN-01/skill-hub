---
name: git-plumbing-and-porcelain
description: "What is inside .git and plumbing vs porcelain commands. Use when asked what the .git folder contains."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Plumbing and Porcelain"
  category: git-internals
  source: "Pro Git, 2nd edition"
  pages: "420-421"
---

# Plumbing and Porcelain

**Porcelain** commands are for people (`add`, `commit`, `log`); **plumbing** commands have stable output for scripts.

## Inside `.git`

| Path | Holds |
|---|---|
| `HEAD` | the current branch |
| `config` | repository settings |
| `index` | staging area |
| `objects/` | all content |
| `refs/`, `packed-refs` | branches and tags |
| `logs/` | reflogs |
| `hooks/` | scripts run on events |
| `info/exclude` | private ignore patterns |

```bash
ls .git
cat .git/HEAD
git rev-parse --git-dir --show-toplevel
```

## For scripts

| Instead of | Use |
|---|---|
| parsing `git status` | `git status --porcelain=v2 --branch` |
| parsing `git branch` | `git for-each-ref --format=... refs/heads` |
| reading ref files | `git rev-parse`, `git update-ref` |
| parsing `git log` | `git rev-list`, `git log --format=...` |
| listing files | `git ls-files -z` |
| comparing trees | `git diff-tree -r --name-status A B` |

```bash
git status --porcelain=v2 --branch
git for-each-ref --format='%(refname:short) %(upstream:short)' refs/heads
git rev-list --count HEAD
git ls-files
git diff-tree -r --name-status HEAD~1 HEAD
git rev-parse --abbrev-ref HEAD
```

## Rules

- Do not edit files in `.git` by hand; use the commands.
- `.git` may be a file (worktrees, submodules): ask `git rev-parse --git-dir`.
- Use `-z` output when file names may contain spaces or newlines.

## Related skills

- `git-getting-a-git-repository` - Getting a Git Repository
- `git-objects` - Git Objects
- `git-hooks` - Git Hooks
- `git-as-a-client` - Git as a Client

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 420-421, CC BY-NC-SA 3.0._
