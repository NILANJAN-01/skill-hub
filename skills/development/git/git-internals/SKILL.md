---
name: git-internals
description: "How git works inside and how to rescue a repo: objects, refs, packfiles, refspecs, transfer protocols, gc, recovering lost commits or branches, shrinking a large repo. Use when commits are lost, a repo is corrupt or too big, or when explaining the .git folder."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git: internals and recovery"
  category: git-internals
  source: "Pro Git, 2nd edition"
---

# Git: internals and recovery

Each topic below has a short guide with tested commands, safety rules and fixes. Read the one that matches the task, not all of them.

## Procedure

1. **Look before acting.** Run the read-only commands below and note the current branch, uncommitted work and whether the commits involved are already pushed.
2. **Pick one topic** from the table and read its `guide.md`. The `playbook.md`, `procedures.md` and `source-text.md` files beside it hold longer book material; open them only when the guide is not enough.
3. **Run the commands one step at a time** and check `git status` after each.
4. **Finish by showing the result**: `git status -sb` and the relevant part of `git log`.

```bash
git reflog -10
git fsck --no-dangling
git count-objects -vH
git cat-file -t HEAD
git cat-file -p HEAD
```

## Topics

| What it covers | Guide |
|---|---|
| What is inside .git and plumbing vs porcelain commands. Use when asked what the .git folder contains. | [plumbing-and-porcelain](references/plumbing-and-porcelain/guide.md) |
| Git internals: blob, tree and commit objects and the .git/objects store. Use when you need to inspect how git stores data. | [objects](references/objects/guide.md) |
| Git refs internals: refs/heads, HEAD, update-ref, symbolic-ref. Use when asked what a ref is or to repair .git/refs. | [references](references/references/guide.md) |
| How git packs objects: loose vs packfiles, delta compression, git gc. Use when asked why .git is large or what .pack files are. | [packfiles](references/packfiles/guide.md) |
| Git refspecs: custom fetch and push mappings (+src:dst). Use when editing remote.<name>.fetch or mapping refs. | [the-refspec](references/the-refspec/guide.md) |
| How git fetch and push work on the wire: dumb and smart HTTP, send-pack, upload-pack. Use when you need to debug protocol-level problems. | [transfer-protocols](references/transfer-protocols/guide.md) |
| Recover lost commits (reflog, fsck) and shrink a repository (gc, large files). Use when you are after reset --hard or for a huge .git. | [maintenance-and-data-recovery](references/maintenance-and-data-recovery/guide.md) |

## Safety rules

- Ask before anything that discards work or rewrites shared history: `reset --hard`, `clean -f`, `restore FILE`, `branch -D`, `push --force`, and rebasing or amending pushed commits.
- Before a risky step, keep a way back: `git branch backup/NAME`.
- Prefer `git push --force-with-lease` to `--force`, and `git revert` for commits others already have.
- Never print or commit credentials, private keys or tokens.
