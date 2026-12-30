---
name: git-customization
description: "Customise git: config settings, line endings, .gitattributes, diff and merge drivers, client and server hooks, commit-message and push policies, environment variables. Use when running a script on commit or push, or changing how git behaves for a repo or file type."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git: configuration and hooks"
  category: git-customization
  source: "Pro Git, 2nd edition"
---

# Git: configuration and hooks

Each topic below has a short guide with tested commands, safety rules and fixes. Read the one that matches the task, not all of them.

## Procedure

1. **Look before acting.** Run the read-only commands below and note the current branch, uncommitted work and whether the commits involved are already pushed.
2. **Pick one topic** from the table and read its `guide.md`. The `playbook.md`, `procedures.md` and `source-text.md` files beside it hold longer book material; open them only when the guide is not enough.
3. **Run the commands one step at a time** and check `git status` after each.
4. **Finish by showing the result**: `git status -sb` and the relevant part of `git log`.

```bash
git config --list --show-origin
git config core.autocrlf
git check-attr -a app.py
```

## Topics

| What it covers | Guide |
|---|---|
| Change git settings: editor, pager, colours, diff/merge tools, autocrlf, whitespace. Use when handling git config or CRLF problems. | [configuration](references/configuration/guide.md) |
| Set per-file git behaviour in .gitattributes: binary files, diff filters, export-ignore. Use when handling .gitattributes questions. | [attributes](references/attributes/guide.md) |
| Write git hooks (pre-commit, commit-msg, pre-push, pre-receive). Use when you need to run a script automatically on commit, push or merge. | [hooks](references/hooks/guide.md) |
| Enforce commit-message format, file ACLs and push rules with git hook scripts. Use when handling a team commit or push policy. | [an-example-git-enforced-policy](references/an-example-git-enforced-policy/guide.md) |
| Git environment variables (GIT_DIR, GIT_EDITOR, GIT_SSH_COMMAND, GIT_TRACE). Use when handling a GIT_* variable or to trace git. | [environment-variables](references/environment-variables/guide.md) |

## Safety rules

- Ask before anything that discards work or rewrites shared history: `reset --hard`, `clean -f`, `restore FILE`, `branch -D`, `push --force`, and rebasing or amending pushed commits.
- Before a risky step, keep a way back: `git branch backup/NAME`.
- Prefer `git push --force-with-lease` to `--force`, and `git revert` for commits others already have.
- Never print or commit credentials, private keys or tokens.
