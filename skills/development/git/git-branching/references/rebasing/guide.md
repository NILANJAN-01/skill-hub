# Rebasing

Rebase replays your commits on a new base, giving straight history and **new commit hashes**.

## Basic rebase

```bash
git switch feature
git rebase main
git log --oneline --graph -5
git switch main
git merge --ff-only feature
```

## Move part of a branch

```bash
git switch -c client feature
echo "c" > c.txt
git add c.txt
git commit -m "Client work"
git rebase --onto main feature client
git log --oneline main..client
```

## Conflicts

```bash
git switch topic
git rebase main    # conflicts
git status
printf '# Demo\n\nHello\n' > README.md
git add README.md
git rebase --continue
```

`git rebase --abort` returns to the start; `--skip` drops the current commit. During a rebase "ours" is the base and "theirs" is your commit.

## Useful options

| Option | Effect |
|---|---|
| `-i` | reorder, squash, reword (see `git-power-tools` (rewriting-history)) |
| `--autostash` | stash and restore local edits |
| `--update-refs` | move stacked branches too |
| `--rebase-merges` | keep merge commits |

## Safety rules

- Never rebase commits others have built on without agreement.
- Make a backup first: `git branch backup`. Undo a finished rebase with `git reset --hard ORIG_HEAD`.
- Push a rebased branch with `git push --force-with-lease`, never plain `--force`.

## Fixes

- Someone force-pushed your upstream: `git pull --rebase`.
- Same conflict on every commit: squash first, or enable [rerere](../rerere/guide.md).
- `cannot rebase: You have unstaged changes`: commit, stash or `--autostash`.

## Related skills

- `git-power-tools` (rewriting-history) - Rewriting History
- `git-collaboration` (distributed-git-contributing-to-a-project) - Contributing to a Project
- `git-collaboration` (distributed-git-maintaining-a-project) - Maintaining a Project
- [advanced-merging](../advanced-merging/guide.md) - Advanced Merging

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 101-110, CC BY-NC-SA 3.0._
