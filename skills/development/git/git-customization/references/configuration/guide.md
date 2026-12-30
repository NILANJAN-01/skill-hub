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
- Whole files show as changed: line endings; add `.gitattributes` (see [attributes](../attributes/guide.md)).
- `warning: LF will be replaced by CRLF`: expected with `autocrlf=true`.
- `detected dubious ownership`: only for folders you trust, `git config --global --add safe.directory PATH`.
- Broken config file: the error names the line; `git config --global --edit`.

## Related skills

- `git-getting-started` (first-time-git-setup) - First-Time Git Setup
- `git-getting-started` (setup-and-config) - Setup and Config
- [an-example-git-enforced-policy](../an-example-git-enforced-policy/guide.md) - An Example Git-Enforced Policy
- [environment-variables](../environment-variables/guide.md) - Environment Variables

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 342-352, CC BY-NC-SA 3.0._
