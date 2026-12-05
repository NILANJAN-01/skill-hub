---
name: git-in-powershell
description: "Set up git in PowerShell with posh-git: prompt status and tab completion. Use when handling a git prompt on Windows PowerShell."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git in PowerShell"
  category: git-integrations
  source: "Pro Git, 2nd edition"
  pages: "469-471"
---

# Git in PowerShell

posh-git adds branch status to the PowerShell prompt and tab completion for git.

## Install

```text
Get-Command git                                  # git must be on PATH
Install-Module posh-git -Scope CurrentUser -Force
Import-Module posh-git
Add-PoshGitToProfile
```

If scripts are blocked:

```text
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Update: `Update-Module posh-git`.

## Prompt

`[main ≡ +1 ~2 -0 | +0 ~1 -0 !]`: branch, upstream state (`≡` same, `↑` ahead, `↓` behind), staged changes, then unstaged ones.

## PowerShell quoting

| Problem | Write |
|---|---|
| `HEAD^`, `@{u}`, `stash@{0}` | quote: `'HEAD^'`, `'@{u}'` |
| `$` in a format string | single quotes |
| `--` swallowed | `git log '--' path` or `git --% ...` |
| chaining in Windows PowerShell 5 | `a; if ($?) { b }` (no `&&`) |

## Rules and fixes

- Installing modules and changing execution policy change the user's environment: ask first; never use `-ExecutionPolicy Unrestricted`.
- `Install-Module` fails on old systems: `[Net.ServicePointManager]::SecurityProtocol = 'Tls12'`.
- `Add-PoshGitToProfile` not recognized: import the module first.
- Slow prompt in huge repositories: `$GitPromptSettings.EnableFileStatus = $false`.
- Garbled non-ASCII paths: `git config --global core.quotePath false`.

## Related skills

- `git-installing-git` - Installing Git
- `git-scripting-github` - Scripting GitHub
- `git-configuration` - Git Configuration

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 469-471, CC BY-NC-SA 3.0._
