---
name: git-revision-selection
description: "Pick commits and ranges: SHA, HEAD~2, HEAD^, .., ..., @{n}. Use when asked what ^, ~ or .. mean."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Revision Selection"
  category: git-power-tools
  source: "Pro Git, 2nd edition"
  pages: "224-232"
---

# Revision Selection

Ways to name commits.

| Syntax | Meaning |
|---|---|
| `abc1234` | short hash |
| `HEAD`, `main`, `v1.0` | ref names |
| `HEAD^`, `HEAD~1` | first parent |
| `HEAD~3` | three first-parents back |
| `HEAD^2` | second parent of a merge |
| `main@{1}`, `main@{yesterday}` | earlier position, from the local reflog |
| `@{u}` | upstream of the current branch |
| `:/word` | newest commit whose message matches |
| `v1.0^{commit}` | the commit a tag points to |
| `HEAD:app.py` / `:app.py` | file in a commit / in the index |

| Range | Commits |
|---|---|
| `main..feature` | in feature, not in main |
| `main...feature` | in either, not both |
| `feature --not main` | same as `main..feature` |

```bash
git rev-parse --short HEAD
git rev-parse HEAD^ HEAD~2
git show -s --oneline ':/greeting'
git show HEAD:app.py
git log --oneline main..feature
git log --oneline --left-right main...feature
git log --oneline @{u}..
git rev-parse 'v1.0^{commit}'
git merge-base main feature
git reflog -5
git diff --stat main...feature
```

In `git diff`, `A...B` means changes on B since it split from A; `A..B` just compares the two ends.

## Fixes

- `ambiguous argument`: put `--` before file names, or the ref does not exist (fetch it).
- `short object ID is ambiguous`: use more characters.
- PowerShell and cmd mangle `^` and `{}`: quote the argument (`'HEAD^'`, `'@{u}'`).
- `log for 'main' only has N entries`: reflogs are local and expire; a fresh clone has almost none.

## Related skills

- `git-references` - Git References
- `git-viewing-the-commit-history` - Viewing the Commit History
- `git-as-a-client` - Git as a Client
- `git-branches-in-a-nutshell` - Branches in a Nutshell

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 224-232, CC BY-NC-SA 3.0._
