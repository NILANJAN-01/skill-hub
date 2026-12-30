---
name: git-collaboration
description: "Work with git remotes and hosts: SSH keys, saved credentials, forks, pull requests, patches, maintaining a repo, GitHub automation, and hosting a git server. Use when git asks for a password, permission is denied, or when contributing to or hosting a repository."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git: remotes, hosting and pull requests"
  category: git-collaboration
  source: "Pro Git, 2nd edition"
---

# Git: remotes, hosting and pull requests

Each topic below has a short guide with tested commands, safety rules and fixes. Read the one that matches the task, not all of them.

## Procedure

1. **Look before acting.** Run the read-only commands below and note the current branch, uncommitted work and whether the commits involved are already pushed.
2. **Pick one topic** from the table and read its `guide.md`. The `playbook.md`, `procedures.md` and `source-text.md` files beside it hold longer book material; open them only when the guide is not enough.
3. **Run the commands one step at a time** and check `git status` after each.
4. **Finish by showing the result**: `git status -sb` and the relevant part of `git log`.

```bash
git remote -v
git fetch origin
git remote show origin
git log --oneline origin/main..main
```

## Topics

| What it covers | Guide |
|---|---|
| Manage git remotes: add, show, fetch, pull, push, rename, remove. Use when you need to add or change a remote URL. | [working-with-remotes](references/working-with-remotes/guide.md) |
| Compare local, HTTP, SSH and git:// protocols for a repository. Use when you need to choose between HTTPS and SSH URLs. | [the-protocols](references/the-protocols/guide.md) |
| Host a git repository on your own server: bare repo over SSH. Use when you need to self-host a repository. | [getting-git-on-a-server](references/getting-git-on-a-server/guide.md) |
| Create an SSH key for GitHub, GitLab or a git server with ssh-keygen, add it to the agent and test it. Use when you see Permission denied (publickey). | [generating-your-ssh-public-key](references/generating-your-ssh-public-key/guide.md) |
| Set up an SSH git server: git user, authorized_keys, bare repo, git-shell. Use when you need to self-host for several developers. | [setting-up-the-server](references/setting-up-the-server/guide.md) |
| Serve git repositories read-only over git:// with git daemon. Use when handling fast public read access. | [daemon](references/daemon/guide.md) |
| Serve git over HTTP(S) with git-http-backend and authenticated push. Use when you need to host a repo over HTTP. | [smart-http](references/smart-http/guide.md) |
| Browse a git repository in a web browser with GitWeb or git instaweb. Use when handling a simple web viewer. | [gitweb](references/gitweb/guide.md) |
| Contribute with plain git: commit guidelines, team workflows, patches by email. Use when you need to prepare commits or patches for upstream. | [distributed-git-contributing-to-a-project](references/distributed-git-contributing-to-a-project/guide.md) |
| Maintain a project with plain git: apply patches, review branches, cut releases. Use when integrating other people's work. | [distributed-git-maintaining-a-project](references/distributed-git-maintaining-a-project/guide.md) |
| Contribute on GitHub: fork, branch, pull request, sync with upstream. Use when you need to open or update a pull request or sync a fork. | [github-contributing-to-a-project](references/github-contributing-to-a-project/guide.md) |
| Maintain a GitHub repo: collaborators, merging pull requests, notifications, README. Use when administering a GitHub project. | [github-maintaining-a-project](references/github-maintaining-a-project/guide.md) |
| Automate GitHub with webhooks, the REST API and Octokit. Use when you need to script GitHub or react to push and PR events. | [scripting-github](references/scripting-github/guide.md) |
| Stop git asking for passwords: credential helpers and Git Credential Manager. Use when git prompts on every push or pull. | [credential-storage](references/credential-storage/guide.md) |

## Safety rules

- Ask before anything that discards work or rewrites shared history: `reset --hard`, `clean -f`, `restore FILE`, `branch -D`, `push --force`, and rebasing or amending pushed commits.
- Before a risky step, keep a way back: `git branch backup/NAME`.
- Prefer `git push --force-with-lease` to `--force`, and `git revert` for commits others already have.
- Never print or commit credentials, private keys or tokens.
