---
name: git-getting-a-git-repository
description: "'Start a repository with git init or git clone. Use when you need to create a repo, put a project under git, or clone one.'"
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Getting a Git Repository"
  category: git-getting-started
  source: "Pro Git, 2nd edition"
  pages: "32-34"
---

# Getting a Git Repository

## New repository from an existing folder

```bash
mkdir ../project && cd ../project
echo "hello" > main.c
git init -b main
printf 'build/\n*.log\n' > .gitignore
git status
git add .
git commit -m "Initial commit"
```

Add the `.gitignore` before the first `git add .` so build output and secrets never enter history.

## Clone

```bash
git clone ../origin.git ../copy
git clone --branch feature --single-branch ../origin.git ../only-feature
git clone --depth 1 "file://$(cd ../origin.git && pwd)" ../shallow
git clone --recurse-submodules ../origin.git ../with-subs
```

From a host:

```sh
git clone https://github.com/OWNER/REPO.git
git clone git@github.com:OWNER/REPO.git myfolder
```

## Publish a new repository

```bash
git remote set-url origin ../backup.git
git push -u origin main
git remote -v
```

## Rules and fixes

- Check you are not already inside a repository (`git rev-parse --show-toplevel`) before `git init`.
- `destination path 'X' already exists and is not an empty directory`: clone into a new folder name.
- Shallow clone needs full history: `git fetch --unshallow`.
- `Repository not found` or `Permission denied (publickey)`: check the URL and your access (see `git-generating-your-ssh-public-key`).
- `remote origin already exists`: `git remote set-url origin URL`.

## Related skills

- `git-getting-git-on-a-server` - Getting Git on a Server
- `git-the-protocols` - The Protocols
- `git-recording-changes-to-the-repository` - Recording Changes to the Repository
- `git-submodules` - Submodules

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 32-34, CC BY-NC-SA 3.0._
