# Rerere

"Reuse recorded resolution": git remembers how you solved a conflict and applies it when the same one returns. Useful for long-lived branches and repeated rebases.

## Enable and use

```bash
git config rerere.enabled true
git merge topic    # conflicts
git rerere status
printf '# Demo\n\nHello from both\n' > README.md
git rerere diff
git add README.md
git commit --no-edit
git reset --hard HEAD~1
git merge topic    # conflicts
cat README.md
git add README.md
git commit --no-edit
```

The second merge prints `Resolved 'README.md' using previous resolution`. The file is fixed but still unmerged: check it, then add. To stage automatically: `git config rerere.autoUpdate true`.

## Commands

| Command | Purpose |
|---|---|
| `git rerere status` | files being recorded |
| `git rerere diff` | resolution so far |
| `git rerere forget PATH` | drop a wrong resolution |
| `git rerere gc` | prune old records |
| `git checkout --conflict=merge PATH` | bring the markers back |

## A wrong resolution

```bash
git config rerere.enabled true
git merge topic    # conflicts
echo "wrong" > README.md
git add README.md
git commit --no-edit
git reset --hard HEAD~1
git merge topic    # conflicts
git rerere forget README.md
git checkout --conflict=merge README.md
grep -c '^<<<<<<<' README.md
```

## Rules and fixes

- Review every reused resolution and run the tests: the surrounding code may have changed.
- Records live in `.git/rr-cache` and are not pushed.
- Nothing recorded: enable it **before** the conflicting merge.
- `reset --hard` in the examples discards work: confirm first on a real repository.

## Related skills

- [advanced-merging](../advanced-merging/guide.md) - Advanced Merging
- [rebasing](../rebasing/guide.md) - Rebasing
- [basic-branching-and-merging](../basic-branching-and-merging/guide.md) - Basic Branching and Merging
- `git-power-tools` (reset-demystified) - Reset Demystified

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 294-301, CC BY-NC-SA 3.0._
