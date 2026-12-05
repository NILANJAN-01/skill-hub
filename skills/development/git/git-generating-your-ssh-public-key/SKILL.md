---
name: git-generating-your-ssh-public-key
description: "'Create an SSH key for GitHub, GitLab or a git server with ssh-keygen, add it to the agent and test it. Use when you see Permission denied (publickey).'"
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Generating Your SSH Public Key"
  category: git-collaboration
  source: "Pro Git, 2nd edition"
  pages: "118-119"
---

# Generating Your SSH Public Key

## Look for an existing key first

```sh
ls -al ~/.ssh
```

`id_ed25519.pub` or `id_rsa.pub` is a public key; reuse it if the user wants.

## Create

```sh
ssh-keygen -t ed25519 -C "you@example.com"
ssh-keygen -t rsa -b 4096 -C "you@example.com"    # only for old servers
```

Accept the default path unless a file already exists there. Let the user type a passphrase.

## Load into the agent

```sh
eval "$(ssh-agent -s)" && ssh-add ~/.ssh/id_ed25519
```

Windows PowerShell (administrator for the first line):

```text
Get-Service ssh-agent | Set-Service -StartupType Automatic
Start-Service ssh-agent
ssh-add $env:USERPROFILE\.ssh\id_ed25519
```

## Register and test

Copy the **`.pub`** file to the host's SSH keys page, or to `~/.ssh/authorized_keys` on your server.

```sh
cat ~/.ssh/id_ed25519.pub
ssh -T git@github.com
ssh -T git@gitlab.com
```

## Several accounts

In `~/.ssh/config`:

```text
Host github-work
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_work
    IdentitiesOnly yes
```

Then use `git@github-work:OWNER/REPO.git`.

## Safety rules

- Never show, copy or upload the private key (the file without `.pub`).
- Never overwrite an existing key: ask, or choose another file name.

## Fixes

- `Permission denied (publickey)`: `ssh -vT git@HOST` shows which keys are offered; add the key to the agent and the host.
- `UNPROTECTED PRIVATE KEY FILE`: `chmod 600 ~/.ssh/id_ed25519`.
- `Host key verification failed`: compare the fingerprint with the host's published one before accepting.
- Port 22 blocked: GitHub also listens at `ssh.github.com` port 443.

## Related skills

- `git-setting-up-the-server` - Setting Up the Server
- `git-getting-git-on-a-server` - Getting Git on a Server
- `git-the-protocols` - The Protocols
- `git-credential-storage` - Credential Storage

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 118-119, CC BY-NC-SA 3.0._
