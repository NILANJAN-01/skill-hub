# Basic Snapshotting

The commands that move changes between the working tree, the staging area (index) and history.

## Which command

| Goal | Command |
|---|---|
| See what changed | `git status -sb` |
| Stage a file / all tracked changes / everything | `git add FILE` / `git add -u` / `git add -A` |
| Diff not yet staged / staged | `git diff` / `git diff --staged` |
| Commit staged changes | `git commit -m "message"` |
| Unstage, keep the edit | `git restore --staged FILE` |
| Discard an edit (cannot be undone) | `git restore FILE` |
| Delete a file and stage that | `git rm FILE` |
| Stop tracking but keep the file | `git rm --cached FILE` |
| Rename and stage | `git mv OLD NEW` |
| List / delete untracked files | `git clean -n` / `git clean -fd` |

## Example

```bash
echo "change" >> app.py
echo "new" > notes.txt
git status -sb
git diff
git add app.py notes.txt
git diff --staged
git restore --staged notes.txt
git commit -m "Update app"
git mv app.py main.py
git rm --cached .gitignore
git clean -n
git status -sb
```

## Safety rules

- Run `git status` first and say what will change.
- `git restore FILE`, `git reset --hard` and `git clean -f` destroy uncommitted work. Ask first; `git stash push -u` keeps a copy.

## Fixes

- `nothing added to commit`: stage first, or use `git commit -a` (tracked files only).
- `pathspec 'X' did not match any files`: check the spelling and the current folder; for a new file use `git add`.
- `error: the following file has local modifications` from `git rm`: commit first, or `--cached` to keep the file.

## Related skills

- [recording-changes-to-the-repository](../recording-changes-to-the-repository/guide.md) - Recording Changes to the Repository
- `git-branching` (basic-branching-and-merging) - Basic Branching and Merging
- `git-power-tools` (interactive-staging) - Interactive Staging
- [undoing-things](../undoing-things/guide.md) - Undoing Things

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 487-489, CC BY-NC-SA 3.0._
