---
name: git-installing-git
description: "Install or upgrade git on Linux, macOS or Windows. Use when you need to install git or for git: command not found."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Installing Git"
  category: git-getting-started
  source: "Pro Git, 2nd edition"
  pages: "24-27"
---

# Installing Git

Check first: `git --version`. Install or upgrade only if it is missing or too old.

```bash
git --version
git --exec-path
```

## Linux

```sh
sudo apt-get update && sudo apt-get install -y git     # Debian, Ubuntu
sudo dnf install -y git                                # Fedora, RHEL
sudo pacman -S git                                     # Arch
sudo apk add git                                       # Alpine
```

Newest version on Ubuntu: `sudo add-apt-repository ppa:git-core/ppa`, then update and install.

## macOS

```sh
xcode-select --install      # Apple's command line tools
brew install git            # newer version, with Homebrew
```

## Windows

```sh
winget install --id Git.Git -e
winget upgrade --id Git.Git -e
```

Or the installer from https://git-scm.com/download/win.

## From source

Only when packages are too old. Needs a compiler and the curl, expat, openssl and zlib development packages.

```sh
git clone https://github.com/git/git.git && cd git
make prefix=/usr/local all
sudo make prefix=/usr/local install
```

## Rules and fixes

- Installing needs administrator rights and changes the system: tell the user the command and get a yes first.
- `git: command not found` after installing: open a new terminal; check PATH (`which git`, or `where.exe git` on Windows).
- Still the old version: another `git` comes first on PATH; `which -a git` lists them all.
- After installing, set your identity (see `git-first-time-git-setup`).

## Related skills

- `git-gitweb` - GitWeb
- `git-in-powershell` - Git in PowerShell
- `git-as-a-client` - Git as a Client
- `git-jgit` - JGit

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 24-27, CC BY-NC-SA 3.0._
