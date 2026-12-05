---
name: git-viewing-the-commit-history
description: "View and filter history with git log (--oneline, --graph, --stat, by author or date). Use when you need to see or format the commit log."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Viewing the Commit History"
  category: git-getting-started
  source: "Pro Git, 2nd edition"
  pages: "46-52"
---

# Viewing the Commit History

Read history without changing anything.

## Shapes

```bash
git log --oneline -10
git log --oneline --graph --decorate --all
git log -p -2
git log --stat -3
git log --pretty=format:'%h %an %ad %s' --date=short
git show HEAD --stat
```

## Filters

```bash
git log --since='2 weeks ago' --until=now --oneline
git log --author='Test' --oneline
git log --grep='greeting' -i --oneline
git log -S'greet' --oneline
git log --oneline -- src/
git log --follow --oneline -- README.md
git log --no-merges --oneline main..feature
git log -L1,2:app.py --oneline
git shortlog -sn HEAD
```

| Format | Meaning |
|---|---|
| `%h` / `%H` | short / full hash |
| `%an`, `%ae` | author name, email |
| `%ad`, `%ar` | author date, relative |
| `%s`, `%d` | subject, ref names |

## Fixes

- Output stuck in a pager: `git --no-pager log` or limit with `-n`.
- `-S` finds commits that changed how often a string occurs; `-G'regex'` finds any changed line matching it.
- `unknown revision or path not in the working tree`: put `--` before paths, and fetch if the branch is remote.
- A commit is missing: it is on another branch (`--all`) or was removed (`git reflog`).
- `--all-match` makes several `--grep` filters all required; by default any one matches.

## Related skills

- `git-searching` - Searching
- `git-distributed-git-maintaining-a-project` - Maintaining a Project
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project
- `git-rewriting-history` - Rewriting History

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 46-52, CC BY-NC-SA 3.0._
