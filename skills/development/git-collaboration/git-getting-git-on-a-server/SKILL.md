---
name: git-getting-git-on-a-server
description: "Host a git repository on your own server: bare repo over SSH. Use when you need to self-host a repository."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Getting Git on a Server"
  category: git-collaboration
  source: "Pro Git, 2nd edition"
  pages: "116-118"
---

# Getting Git on a Server

A server repository is a **bare** repository: only the git data, no working files.

## Create

```bash
git clone --bare . ../my_project.git
git init --bare --initial-branch=main ../empty.git
git -C ../my_project.git rev-parse --is-bare-repository
```

Group-writable for several users:

```bash
git init --bare --shared=group ../team.git
git -C ../team.git config core.sharedRepository
```

## Publish over SSH

```sh
scp -r my_project.git user@server:/srv/git/
git clone user@server:/srv/git/my_project.git
```

## Connect an existing repository

```bash
git init --bare --initial-branch=main ../server.git
git remote add server ../server.git
git push -u server main
git push server --tags
git ls-remote server
```

## Choosing access

| Way | Good for |
|---|---|
| SSH accounts | small trusted team |
| one `git` user with many keys | team without per-person accounts (`git-setting-up-the-server`) |
| smart HTTP | passwords or anonymous read (`git-smart-http`) |
| hosted service (GitHub, GitLab, Gitea) | issues, reviews, permissions |

## Safety rules

- Do not push into a non-bare repository's checked-out branch.
- Copying to a server and changing permissions need the user's approval.

## Fixes

- `refusing to update checked out branch`: the target is not bare.
- `insufficient permission for adding an object`: group ownership and `core.sharedRepository`.
- Clone says `you appear to have cloned an empty repository`: nothing pushed yet.
- Default branch wrong: `git -C repo.git symbolic-ref HEAD refs/heads/main`.

## Related skills

- `git-the-protocols` - The Protocols
- `git-getting-a-git-repository` - Getting a Git Repository
- `git-setting-up-the-server` - Setting Up the Server
- `git-daemon` - Git Daemon

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 116-118, CC BY-NC-SA 3.0._
