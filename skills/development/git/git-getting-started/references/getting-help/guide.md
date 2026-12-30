# Getting Help

Where to read the documentation for any git command.

## Commands

| Need | Command |
|---|---|
| Short option list in the terminal | `git COMMAND -h` |
| Full manual page (may open a browser on Windows) | `git help COMMAND` |
| All commands | `git help -a` |
| Concept guides | `git help -g`, then `git help GUIDE` |
| Config keys | `git help -c` |
| What an alias expands to | `git config --get alias.NAME` |

```bash
git add -h || true
git help -a | head -20
git help -g
git help -c | grep -i '^core\.editor'
```

Opens a pager or browser, so run by hand:

```sh
git help commit
man git-rebase
git help gitignore
```

## Fixes

- `git: 'X' is not a git command`: check the spelling; `git help -a` lists what is installed, including `git-X` programs on PATH.
- `No manual entry for git-X`: the docs package is missing; use `git X -h` or https://git-scm.com/docs.
- `git COMMAND -h` exits with status 129; that is normal.
- An agent should prefer `-h` (never blocks) over `git help` (may start a pager or browser).

## Related skills

- [setup-and-config](../setup-and-config/guide.md) - Setup and Config
- `git-customization` (configuration) - Git Configuration

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 30-31, CC BY-NC-SA 3.0._
