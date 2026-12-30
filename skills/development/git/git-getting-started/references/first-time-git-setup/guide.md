# First-Time Git Setup

Settings every new machine needs. Check what exists before writing.

## Identity and defaults

```bash
git config --global --list --show-origin
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
git config --global core.editor "nano"
git config --global pull.ff only
git config --get user.name
git config --show-origin --get user.email
```

Pick one editor value:

| Editor | `core.editor` |
|---|---|
| VS Code | `code --wait` |
| Vim / Nano | `vim` / `nano` |
| Notepad++ (Windows) | `'C:/Program Files/Notepad++/notepad++.exe' -multiInst -notabbar -nosession -noPlugin` |

```bash
git config --global core.editor "'C:/Program Files/Notepad++/notepad++.exe' -multiInst -notabbar -nosession -noPlugin"
git config --get core.editor
```

## Line endings

- Windows: `git config --global core.autocrlf true`
- macOS and Linux: `git config --global core.autocrlf input`
- Better for teams: commit a `.gitattributes` with `* text=auto`.

## Per repository

Omit `--global` to override for one repository, for example a work email.

```bash
git config user.email "you@work.example"
git config --show-scope --get-all user.email
```

## Rules and fixes

- Never invent a name or email: ask the user, and do not overwrite existing values without asking.
- `Please tell me who you are`: set `user.name` and `user.email`, then commit again.
- Wrong author on the last commit (not pushed): `git commit --amend --reset-author --no-edit`.
- Unexpected value: `git config --show-origin --get KEY` shows the file that wins (system, then global, then local).

## Related skills

- [setup-and-config](../setup-and-config/guide.md) - Setup and Config
- `git-customization` (configuration) - Git Configuration
- `git-customization` (environment-variables) - Environment Variables
- `git-collaboration` (getting-git-on-a-server) - Getting Git on a Server

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 27-30, CC BY-NC-SA 3.0._
