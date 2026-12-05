---
name: git-the-protocols
description: "Compare local, HTTP, SSH and git:// protocols for a repository. Use when you need to choose between HTTPS and SSH URLs."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "The Protocols"
  category: git-collaboration
  source: "Pro Git, 2nd edition"
  pages: "111-116"
---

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
- Never put a password or token in a remote URL (`git-credential-storage`).
- `Could not resolve host`: URL or network. `Permission denied (publickey)`: SSH key. `certificate problem`: fix the certificate chain; do not turn off verification.
- `transport 'file' not allowed`: local clones inside submodules are blocked by default.

## Related skills

- `git-transfer-protocols` - Transfer Protocols
- `git-getting-git-on-a-server` - Getting Git on a Server
- `git-daemon` - Git Daemon
- `git-getting-a-git-repository` - Getting a Git Repository

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 111-116, CC BY-NC-SA 3.0._
