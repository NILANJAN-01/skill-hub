# The Protocols

## Compare

| Protocol | URL | Auth | Use when | Weakness |
|---|---|---|---|---|
| Local | `/srv/git/p.git`, `file:///srv/git/p.git` | file permissions | shared disk | fragile on network drives |
| SSH | `git@host:path.git`, `ssh://git@host/path.git` | keys | private read and write | no anonymous access |
| HTTPS | `https://host/path.git` | token or password | public read, firewalls | needs web server setup |
| Git | `git://host/path.git` | none | fast public read | unencrypted, port 9418 |

## Local

```bash
git clone ../origin.git ../by-path
git clone "file://$(cd ../origin.git && pwd)" ../by-file
git remote add local_proj ../backup.git
git remote -v
```

A plain path hard-links objects (fast); `file://` copies through the normal transport.

## Switch a remote

```bash
git remote set-url origin https://example.com/owner/repo.git
git remote get-url origin
git remote set-url origin git@example.com:owner/repo.git
git config --global url."git@github.com:".insteadOf https://github.com/
git remote get-url --all origin
```

## Rules and fixes

- Prefer SSH or HTTPS. Avoid `git://` and plain `http://` for anything that matters.
- Never put a password or token in a remote URL ([credential-storage](../credential-storage/guide.md)).
- `Could not resolve host`: URL or network. `Permission denied (publickey)`: SSH key. `certificate problem`: fix the certificate chain; do not turn off verification.
- `transport 'file' not allowed`: local clones inside submodules are blocked by default.

## Related skills

- `git-internals` (transfer-protocols) - Transfer Protocols
- [getting-git-on-a-server](../getting-git-on-a-server/guide.md) - Getting Git on a Server
- [daemon](../daemon/guide.md) - Git Daemon
- `git-getting-started` (getting-a-git-repository) - Getting a Git Repository

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 111-116, CC BY-NC-SA 3.0._
