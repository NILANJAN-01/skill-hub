---
name: git-getting-started
description: "Git basics: install and configure git, SSH identity, create or clone a repo, status, add, commit, log, diff, tags, aliases, and undo mistakes (amend, unstage, restore, revert). Use when setting git up, recording changes or undoing a commit or edit."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git: everyday basics"
  category: git-getting-started
  source: "Pro Git, 2nd edition"
---

# Git: everyday basics

Each topic below has a short guide with tested commands, safety rules and fixes. Read the one that matches the task, not all of them.

## Procedure

1. **Look before acting.** Run the read-only commands below and note the current branch, uncommitted work and whether the commits involved are already pushed.
2. **Pick one topic** from the table and read its `guide.md`. The `playbook.md`, `procedures.md` and `source-text.md` files beside it hold longer book material; open them only when the guide is not enough.
3. **Run the commands one step at a time** and check `git status` after each.
4. **Finish by showing the result**: `git status -sb` and the relevant part of `git log`.

```bash
git status -sb
git diff
git diff --staged
git log --oneline --graph --decorate -10
git restore --staged .
git reflog -5
```

## Topics

| What it covers | Guide |
|---|---|
| Install or upgrade git on Linux, macOS or Windows. Use when you need to install git or for git: command not found. | [installing-git](references/installing-git/guide.md) |
| Set up git on a new machine: user.name, email, editor, default branch. Use when handling first-time setup or Please tell me who you are. | [first-time-git-setup](references/first-time-git-setup/guide.md) |
| Look up git docs with git help, --help and man. Use when asked how to find a git command's options. | [getting-help](references/getting-help/guide.md) |
| Quick reference for git config and git help, including core.editor for common editors. Use when you need to set the git editor. | [setup-and-config](references/setup-and-config/guide.md) |
| Start a repository with git init or git clone. Use when you need to create a repo, put a project under git, or clone one. | [getting-a-git-repository](references/getting-a-git-repository/guide.md) |
| Everyday git: status, add, .gitignore, diff, commit, rm, mv. Use when you need to stage, commit, ignore or rename files. | [recording-changes-to-the-repository](references/recording-changes-to-the-repository/guide.md) |
| View and filter history with git log (--oneline, --graph, --stat, by author or date). Use when you need to see or format the commit log. | [viewing-the-commit-history](references/viewing-the-commit-history/guide.md) |
| Undo git mistakes: amend, unstage, discard changes (restore, reset). Use when committed too early or staged the wrong file. | [undoing-things](references/undoing-things/guide.md) |
| Create, list, push and delete git tags. Use when you need to tag a commit or mark a release version. | [tagging](references/tagging/guide.md) |
| Create git command shortcuts with git config alias. Use when the user wants a git alias or shorter commands. | [aliases](references/aliases/guide.md) |
| Quick reference for git add, status, diff, commit, reset, rm, mv. Use when asked which git command stages, commits or removes files. | [basic-snapshotting](references/basic-snapshotting/guide.md) |

## Safety rules

- Ask before anything that discards work or rewrites shared history: `reset --hard`, `clean -f`, `restore FILE`, `branch -D`, `push --force`, and rebasing or amending pushed commits.
- Before a risky step, keep a way back: `git branch backup/NAME`.
- Prefer `git push --force-with-lease` to `--force`, and `git revert` for commits others already have.
- Never print or commit credentials, private keys or tokens.
