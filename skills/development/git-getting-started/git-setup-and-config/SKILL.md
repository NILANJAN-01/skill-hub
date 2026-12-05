---
name: git-setup-and-config
description: "'Quick reference for git config and git help, including core.editor for common editors. Use when you need to set the git editor.'"
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Setup and Config"
  category: git-getting-started
  source: "Pro Git, 2nd edition"
  pages: "484-486"
---

# Setup and Config

## git config

| Goal | Command |
|---|---|
| Read one value | `git config --get KEY` |
| Read all with their files | `git config --list --show-origin` |
| Set for this repository / this user | `git config KEY VALUE` / `git config --global KEY VALUE` |
| Remove | `git config --global --unset KEY` |
| Edit the file | `git config --global --edit` |

```bash
git config --global core.editor "vim"
git config --get core.editor
git config --list --show-origin
git config --global --unset core.editor
git var GIT_EDITOR
```

## Editor values

| Editor | `core.editor` |
|---|---|
| VS Code | `code --wait` |
| Sublime Text | `subl -n -w` |
| Vim / Neovim / Nano / Emacs | `vim` / `nvim` / `nano` / `emacs` |
| Notepad++ (Windows) | `'C:/Program Files/Notepad++/notepad++.exe' -multiInst -notabbar -nosession -noPlugin` |
| Notepad (Windows) | `notepad` |

A graphical editor needs its wait flag, otherwise git reads the message before you finish.

## Fixes

- `Aborting commit due to empty commit message` right after the editor opened: the wait flag is missing.
- `error: There was a problem with the editor`: the command is not on PATH, or a path with spaces needs inner single quotes.
- Setting ignored: `GIT_EDITOR` overrides `core.editor`; `git var GIT_EDITOR` shows the winner.
- Help for a command: `git COMMAND -h` (see `git-getting-help`).

## Related skills

- `git-first-time-git-setup` - First-Time Git Setup
- `git-configuration` - Git Configuration
- `git-credential-storage` - Credential Storage
- `git-aliases` - Git Aliases

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 484-486, CC BY-NC-SA 3.0._
