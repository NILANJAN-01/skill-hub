# Git Daemon

`git daemon` serves repositories over `git://`: fast, **no authentication and no encryption**. Use only for public read access on a trusted network; HTTPS or SSH is better.

## Serve

Only repositories containing `git-daemon-export-ok` are served.

```bash
touch ../origin.git/git-daemon-export-ok
ls ../origin.git/git-daemon-export-ok
```

Runs until stopped:

```sh
git daemon --reuseaddr --base-path=/srv/git/ /srv/git/
git daemon --verbose --listen=127.0.0.1 --port=9418 --base-path=/srv/git /srv/git
git clone git://server/project.git
```

## systemd unit

```ini
[Service]
ExecStart=/usr/bin/git daemon --reuseaddr --base-path=/srv/git/ /srv/git/
User=git
Group=git
Restart=always

[Install]
WantedBy=multi-user.target
```

Save as `/etc/systemd/system/git-daemon.service`, then `sudo systemctl enable --now git-daemon`.

## Safety rules

- Never add `--enable=receive-pack`: anyone who can connect could push.
- Avoid `--export-all`; mark repositories one by one.
- Starting a daemon opens port 9418: ask first.

## Fixes

- `access denied or repository not exported`: missing `git-daemon-export-ok`, wrong `--base-path`, or file permissions for the service user.
- `Connection refused`: daemon not running or firewall closed.
- Push through the same repositories: use SSH ([setting-up-the-server](../setting-up-the-server/guide.md)).

## Related skills

- [the-protocols](../the-protocols/guide.md) - The Protocols
- [getting-git-on-a-server](../getting-git-on-a-server/guide.md) - Getting Git on a Server
- [smart-http](../smart-http/guide.md) - Smart HTTP
- [setting-up-the-server](../setting-up-the-server/guide.md) - Setting Up the Server

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 122-123, CC BY-NC-SA 3.0._
