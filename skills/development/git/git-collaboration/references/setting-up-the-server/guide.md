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

- [getting-git-on-a-server](../getting-git-on-a-server/guide.md) - Getting Git on a Server
- [generating-your-ssh-public-key](../generating-your-ssh-public-key/guide.md) - Generating Your SSH Public Key
- [the-protocols](../the-protocols/guide.md) - The Protocols
- `git-integrations` (as-a-client) - Git as a Client

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 119-122, CC BY-NC-SA 3.0._
