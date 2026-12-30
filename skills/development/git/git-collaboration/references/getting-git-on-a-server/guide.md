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
| one `git` user with many keys | team without per-person accounts ([setting-up-the-server](../setting-up-the-server/guide.md)) |
| smart HTTP | passwords or anonymous read ([smart-http](../smart-http/guide.md)) |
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

- [the-protocols](../the-protocols/guide.md) - The Protocols
- `git-getting-started` (getting-a-git-repository) - Getting a Git Repository
- [setting-up-the-server](../setting-up-the-server/guide.md) - Setting Up the Server
- [daemon](../daemon/guide.md) - Git Daemon

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 116-118, CC BY-NC-SA 3.0._
