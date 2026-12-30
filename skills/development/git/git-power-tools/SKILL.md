---
name: git-power-tools
description: "Advanced git: stash, partial staging, search history, squash, reorder or edit commits, reset, bisect and blame, submodules, signed commits, bundles. Use when finding which commit broke something, cleaning up history, removing a secret, or shelving uncommitted changes."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git: power tools"
  category: git-power-tools
  source: "Pro Git, 2nd edition"
---

# Git: power tools

Each topic below has a short guide with tested commands, safety rules and fixes. Read the one that matches the task, not all of them.

## Procedure

1. **Look before acting.** Run the read-only commands below and note the current branch, uncommitted work and whether the commits involved are already pushed.
2. **Pick one topic** from the table and read its `guide.md`. The `playbook.md`, `procedures.md` and `source-text.md` files beside it hold longer book material; open them only when the guide is not enough.
3. **Run the commands one step at a time** and check `git status` after each.
4. **Finish by showing the result**: `git status -sb` and the relevant part of `git log`.

```bash
git log --oneline -5
git stash list
git log --oneline -S greet
git blame -L 1,2 app.py
git grep -n greet
```

## Topics

| What it covers | Guide |
|---|---|
| Pick commits and ranges: SHA, HEAD~2, HEAD^, .., ..., @{n}. Use when asked what ^, ~ or .. mean. | [revision-selection](references/revision-selection/guide.md) |
| Stage part of a file with git add -p or git add -i. Use when you need to commit only some changes or split a commit. | [interactive-staging](references/interactive-staging/guide.md) |
| Shelve work with git stash and remove untracked files with git clean. Use when you need to switch branches with uncommitted changes. | [stashing-and-cleaning](references/stashing-and-cleaning/guide.md) |
| Sign and verify git commits and tags with GPG. Use when you need to sign commits or tags. | [signing-your-work](references/signing-your-work/guide.md) |
| Search code and history: git grep, log -S, log -G, log -L. Use when you need to find where something is or when it changed. | [searching](references/searching/guide.md) |
| Amend, squash, reorder or drop commits; remove a file or secret from all history. Use when you need to edit past commits. | [rewriting-history](references/rewriting-history/guide.md) |
| Explain git reset --soft, --mixed, --hard and path reset versus checkout. Use when asked what reset does, or before moving a branch back. | [reset-demystified](references/reset-demystified/guide.md) |
| Find which commit broke something with git blame and git bisect. Use when asked who changed a line or what introduced a bug. | [debugging-with-git](references/debugging-with-git/guide.md) |
| Use git submodules: add, clone --recurse-submodules, update, publish. Use when a repo contains another repo or submodule folders are empty. | [submodules](references/submodules/guide.md) |
| Move git history in one file with git bundle, no network. Use when you need to share a repository offline. | [bundling](references/bundling/guide.md) |
| Swap one git object for another with git replace to graft history. Use when you need to join or split history without rewriting it. | [replace](references/replace/guide.md) |

## Safety rules

- Ask before anything that discards work or rewrites shared history: `reset --hard`, `clean -f`, `restore FILE`, `branch -D`, `push --force`, and rebasing or amending pushed commits.
- Before a risky step, keep a way back: `git branch backup/NAME`.
- Prefer `git push --force-with-lease` to `--force`, and `git revert` for commits others already have.
- Never print or commit credentials, private keys or tokens.
