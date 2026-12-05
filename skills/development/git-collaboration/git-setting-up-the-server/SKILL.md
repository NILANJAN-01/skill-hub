---
name: git-setting-up-the-server
description: "Set up an SSH git server: git user, authorized_keys, bare repo, git-shell. Use when you need to self-host for several developers."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Setting Up the Server"
  category: git-collaboration
  source: "Pro Git, 2nd edition"
  pages: "119-122"
---

# Setting Up the Server

SSH server with one `git` user and many keys. The `sh` blocks need administrator rights on the server.

## User and keys

```sh
sudo adduser --disabled-password git
sudo install -d -m 700 -o git -g git /home/git/.ssh
cat id_ed25519.pub | sudo tee -a /home/git/.ssh/authorized_keys
sudo chown git:git /home/git/.ssh/authorized_keys && sudo chmod 600 /home/git/.ssh/authorized_keys
```

## Repository

```sh
sudo install -d -o git -g git /srv/git
sudo -u git git init --bare /srv/git/project.git
```

The same steps on any machine:

```bash
git init --bare --initial-branch=main ../srv/project.git
git remote add server ../srv/project.git
git push server main
git clone ../srv/project.git ../check
```

Client: `git clone git@server:/srv/git/project.git`.

## Restrict the account

Prefix each key in `authorized_keys`:

```text
restrict ssh-ed25519 AAAA... user@host
```

And allow only git commands:

```sh
echo "$(which git-shell)" | sudo tee -a /etc/shells
sudo chsh git -s "$(which git-shell)"
```

## Safety rules

- Show every `sudo` command and get approval. Keep an open root session while changing SSH settings.
- Append to `authorized_keys`; never overwrite it.
- Only public keys belong there.

## Fixes

- Asks for the git user's password: permissions too open on `.ssh` (700) or `authorized_keys` (600), or wrong owner. Check the server's `/var/log/auth.log`.
- `does not appear to be a git repository`: wrong path in the URL.
- `fatal: Interactive git shell is not enabled`: expected with `git-shell`.

## Related skills

- `git-getting-git-on-a-server` - Getting Git on a Server
- `git-generating-your-ssh-public-key` - Generating Your SSH Public Key
- `git-the-protocols` - The Protocols
- `git-as-a-client` - Git as a Client

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 119-122, CC BY-NC-SA 3.0._
