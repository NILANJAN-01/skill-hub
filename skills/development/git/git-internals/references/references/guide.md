# Git References

A ref is a name for a commit, kept in `.git/refs/` or `.git/packed-refs`.

| Ref | Example |
|---|---|
| branch | `refs/heads/main` |
| tag | `refs/tags/v1.0` |
| remote-tracking | `refs/remotes/origin/main` |
| symbolic | `HEAD` points to `refs/heads/main` |

## Read

```bash
git show-ref
git for-each-ref --format='%(objectname:short) %(objecttype) %(refname)'
git symbolic-ref HEAD
git symbolic-ref refs/remotes/origin/HEAD
git rev-parse refs/heads/main
git check-ref-format --branch good/name
```

## Write

```bash
git update-ref refs/heads/test HEAD~1
git update-ref refs/heads/test HEAD "$(git rev-parse refs/heads/test)"
git symbolic-ref HEAD refs/heads/test
git symbolic-ref HEAD refs/heads/main
git update-ref -d refs/heads/test
git pack-refs --all
cat .git/packed-refs
```

The third argument of `update-ref` is the expected old value: the update fails if someone else moved the ref.

## Fixes

- Prefer these commands to editing files: they check names and write the reflog.
- `cannot lock ref ... exists`: a branch `a` blocks `a/b`; rename one, or `git remote prune origin`.
- Stale `*.lock` file: delete it only when no git process is running.
- Broken ref (`bad object`): find the right hash in `.git/logs/` or `git reflog`, then `git update-ref NAME HASH`.
- `HEAD` damaged: `git symbolic-ref HEAD refs/heads/main`.

## Related skills

- [objects](../objects/guide.md) - Git Objects
- `git-branching` (branches-in-a-nutshell) - Branches in a Nutshell
- [maintenance-and-data-recovery](../maintenance-and-data-recovery/guide.md) - Maintenance and Data Recovery
- `git-power-tools` (reset-demystified) - Reset Demystified

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 431-435, CC BY-NC-SA 3.0._
