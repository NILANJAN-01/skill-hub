---
name: git-getting-help
description: "Look up git docs with git help, --help and man. Use when asked how to find a git command's options."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Getting Help"
  category: git-getting-started
  source: "Pro Git, 2nd edition"
  pages: "30-31"
---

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

- `git-setup-and-config` - Setup and Config
- `git-configuration` - Git Configuration

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 30-31, CC BY-NC-SA 3.0._
