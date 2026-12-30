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
- Find which commit introduced a bug: `git bisect` ([debugging-with-git](../debugging-with-git/guide.md)).

## Related skills

- `git-getting-started` (viewing-the-commit-history) - Viewing the Commit History
- [debugging-with-git](../debugging-with-git/guide.md) - Debugging with Git
- `git-integrations` (migrating-to-git) - Migrating to Git
- `git-collaboration` (distributed-git-contributing-to-a-project) - Contributing to a Project

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 245-249, CC BY-NC-SA 3.0._
