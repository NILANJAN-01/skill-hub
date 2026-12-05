---
name: git-configuration
description: "Change git settings: editor, pager, colours, diff/merge tools, autocrlf, whitespace. Use when handling git config or CRLF problems."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git Configuration"
  category: git-customization
  source: "Pro Git, 2nd edition"
  pages: "342-352"
---

# Git Configuration

Levels, weakest first: `--system`, `--global`, `--local` (repository), `--worktree`, then `-c key=value` on the command.

```bash
git config --list --show-origin --show-scope
git config --global core.excludesFile ~/.gitignore_global
git config --global core.pager 'less -FRX'
git config --global color.ui auto
git config --global help.autocorrect prompt
git config --global commit.template ~/.gitmessage
git config --global --unset commit.template
git -c core.pager=cat log -1
```

## Useful defaults

```bash
git config --global init.defaultBranch main
git config --global pull.rebase true
git config --global rebase.autoStash true
git config --global push.autoSetupRemote true
git config --global fetch.prune true
git config --global merge.conflictStyle zdiff3
git config --global diff.algorithm histogram
git config --global rerere.enabled true
```

## Line endings and whitespace

| Key | Value |
|---|---|
| `core.autocrlf` | `true` (Windows), `input` (macOS, Linux) |
| `core.eol` | `lf` or `crlf` for `text` files |
| `core.whitespace` | `trailing-space,space-before-tab` |
| `core.longpaths` | `true` for long Windows paths |

## Diff and merge tools

```bash
git config --global merge.tool vscode
git config --global mergetool.vscode.cmd 'code --wait --merge $REMOTE $LOCAL $BASE $MERGED'
git config --global mergetool.keepBackup false
git config --global diff.tool vscode
git config --global difftool.vscode.cmd 'code --wait --diff $LOCAL $REMOTE'
git config --get mergetool.vscode.cmd
```

## Different identity per folder

```sh
git config --global includeIf."gitdir:~/work/".path ~/.gitconfig-work
```

## Rules and fixes

- Show the current value before changing a global setting; ask first.
- Whole files show as changed: line endings; add `.gitattributes` (see `git-attributes`).
- `warning: LF will be replaced by CRLF`: expected with `autocrlf=true`.
- `detected dubious ownership`: only for folders you trust, `git config --global --add safe.directory PATH`.
- Broken config file: the error names the line; `git config --global --edit`.

## Related skills

- `git-first-time-git-setup` - First-Time Git Setup
- `git-setup-and-config` - Setup and Config
- `git-an-example-git-enforced-policy` - An Example Git-Enforced Policy
- `git-environment-variables` - Environment Variables

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 342-352, CC BY-NC-SA 3.0._
