---
name: git-integrations
description: "Git with other systems: bridge to or migrate from Subversion, Mercurial and Perforce, use git in PowerShell (posh-git), and call git from Java (JGit) or C and other languages (libgit2). Use when converting a repository or embedding git in a program."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git: other systems and libraries"
  category: git-integrations
  source: "Pro Git, 2nd edition"
---

# Git: other systems and libraries

Each topic below has a short guide with tested commands, safety rules and fixes. Read the one that matches the task, not all of them.

## Procedure

1. **Look before acting.** Run the read-only commands below and note the current branch, uncommitted work and whether the commits involved are already pushed.
2. **Pick one topic** from the table and read its `guide.md`. The `playbook.md`, `procedures.md` and `source-text.md` files beside it hold longer book material; open them only when the guide is not enough.
3. **Run the commands one step at a time** and check `git status` after each.
4. **Finish by showing the result**: `git status -sb` and the relevant part of `git log`.

```bash
git --version
git log --oneline -3
```

## Topics

| What it covers | Guide |
|---|---|
| Use git against a Subversion, Mercurial or Perforce server (git svn, git p4). Use when the team repo is not git. | [as-a-client](references/as-a-client/guide.md) |
| Convert a Subversion, Mercurial or Perforce repository to git. Use when you need to import another VCS history. | [migrating-to-git](references/migrating-to-git/guide.md) |
| Set up git in PowerShell with posh-git: prompt status and tab completion. Use when handling a git prompt on Windows PowerShell. | [in-powershell](references/in-powershell/guide.md) |
| Use git from Java with the JGit library. Use when writing Java code that reads or changes a git repository. | [jgit](references/jgit/guide.md) |
| Use git from C, Ruby, .NET or Python through libgit2 bindings. Use when you need to embed git operations in an application. | [libgit2](references/libgit2/guide.md) |

## Safety rules

- Ask before anything that discards work or rewrites shared history: `reset --hard`, `clean -f`, `restore FILE`, `branch -D`, `push --force`, and rebasing or amending pushed commits.
- Before a risky step, keep a way back: `git branch backup/NAME`.
- Prefer `git push --force-with-lease` to `--force`, and `git revert` for commits others already have.
- Never print or commit credentials, private keys or tokens.
