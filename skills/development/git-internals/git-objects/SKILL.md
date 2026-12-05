---
name: git-objects
description: "Git internals: blob, tree and commit objects and the .git/objects store. Use when you need to inspect how git stores data."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git Objects"
  category: git-internals
  source: "Pro Git, 2nd edition"
  pages: "421-431"
---

# Git Objects

Git stores four object types by the hash of their content: **blob** (file data), **tree** (folder listing), **commit** (tree, parents, author, message) and **annotated tag**.

## Inspect

```bash
git cat-file -t HEAD
git cat-file -p HEAD
git cat-file -p 'HEAD^{tree}'
git cat-file -p HEAD:app.py
git cat-file -s HEAD:app.py
git ls-tree -r --long HEAD
git cat-file -p v1.0
git rev-parse --show-object-format
```

## Build a commit by hand

```bash
blob=$(echo 'by hand' | git hash-object -w --stdin)
git update-index --add --cacheinfo 100644,"$blob",hand.txt
tree=$(git write-tree)
commit=$(echo 'Manual commit' | git commit-tree "$tree" -p HEAD)
git update-ref refs/heads/manual "$commit"
git log --oneline -2 manual
git ls-tree manual
```

| Tree mode | Meaning |
|---|---|
| `100644` / `100755` | file / executable |
| `120000` | symbolic link |
| `040000` | folder |
| `160000` | submodule commit |

## Rules and fixes

- Loose objects are zlib-compressed files in `.git/objects/`; never edit them. Read with `git cat-file`.
- Identical content is stored once, whatever the file name.
- `Not a valid object name`: wrong or too short hash, or a shallow/partial clone that lacks it.
- The manual example stages `hand.txt` in the index; undo with `git reset -- hand.txt` in a real repository.

## Related skills

- `git-packfiles` - Packfiles
- `git-references` - Git References
- `git-branches-in-a-nutshell` - Branches in a Nutshell
- `git-reset-demystified` - Reset Demystified

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 421-431, CC BY-NC-SA 3.0._
