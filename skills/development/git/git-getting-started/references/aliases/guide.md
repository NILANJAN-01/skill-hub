# Git Aliases

Short names for long git commands.

## Create and use

```bash
git config --global alias.co checkout
git config --global alias.br branch
git config --global alias.ci commit
git config --global alias.st 'status -sb'
git config --global alias.unstage 'restore --staged --'
git config --global alias.last 'log -1 HEAD --stat'
git config --global alias.lg 'log --oneline --graph --decorate --all'
git st
git last
git lg
```

## Shell aliases (start with `!`)

They run in the repository root, not the current folder.

```bash
git config --global alias.cleanup '!git branch --merged | grep -vE "^[*+]|main|master" | xargs -r git branch -d'
git config --global alias.root '!pwd'
git cleanup
git root
```

## List and remove

```bash
git config --global alias.st status
git config --global --get-regexp '^alias\.'
git config --global --unset alias.st
```

## Rules and fixes

- Show existing aliases before adding one; setting a name again overwrites it silently.
- A `!` alias runs any shell command: read it before copying one from elsewhere.
- Alias ignored: it has the same name as a built-in command, and built-ins win.
- `expansion of alias failed`: do not write `git` inside a non-`!` alias (`'status -sb'`, not `'git status -sb'`).
- On Windows PowerShell, quote with single quotes outside and double quotes inside.

## Related skills

- `git-power-tools` (reset-demystified) - Reset Demystified
- `git-customization` (configuration) - Git Configuration
- [undoing-things](../undoing-things/guide.md) - Undoing Things
- [recording-changes-to-the-repository](../recording-changes-to-the-repository/guide.md) - Recording Changes to the Repository

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 66-68, CC BY-NC-SA 3.0._
