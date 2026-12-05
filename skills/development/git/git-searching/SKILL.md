---
name: git-searching
description: "Search code and history: git grep, log -S, log -G, log -L. Use when you need to find where something is or when it changed."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Searching"
  category: git-power-tools
  source: "Pro Git, 2nd edition"
  pages: "245-249"
---

# Searching

## Search file content

```bash
git grep -n 'greet'
git grep -c 'main'
git grep -n -p 'return 0' -- '*.c'
git grep -i --heading --break 'hello'
git grep -n 'greet' v0.9
git grep -n -e 'def' --and -e 'greet'
git grep -l 'return' -- ':!src'
```

`git grep` searches tracked files only, which skips build output. Add `--untracked` to include new files.

## Search history

```bash
git log --oneline -S'greet'
git log --oneline -G'return .*name'
git log --oneline --grep='readme|greeting' -i -E
git log -L :greet:app.py --oneline
git log --all --oneline -- feature.txt
git log --diff-filter=D --oneline
```

| Option | Finds commits |
|---|---|
| `-S text` | that change the number of occurrences |
| `-G regex` | whose diff has a matching line |
| `--grep regex` | whose message matches |
| `-L :func:file` | that changed a function |
| `--diff-filter=D` | that deleted files |

## Fixes

- No matches (exit 1): add `-i`, check you are at the repository root, or search `--all` history.
- `-L :name:file` says `no match`: the language is not detected; give line numbers (`-L 1,20:file`) or set `*.py diff=python` in `.gitattributes`.
- Find which commit introduced a bug: `git bisect` (`git-debugging-with-git`).

## Related skills

- `git-viewing-the-commit-history` - Viewing the Commit History
- `git-debugging-with-git` - Debugging with Git
- `git-migrating-to-git` - Migrating to Git
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 245-249, CC BY-NC-SA 3.0._
