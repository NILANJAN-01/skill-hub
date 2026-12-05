---
name: git-gitweb
description: "Browse a git repository in a web browser with GitWeb or git instaweb. Use when handling a simple web viewer."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "GitWeb"
  category: git-collaboration
  source: "Pro Git, 2nd edition"
  pages: "125-127"
---

# GitWeb

GitWeb is the simple web viewer that ships with git. For anything permanent a hosted service or cgit is usually better.

## Quick local view

Needs a web server (lighttpd, apache2 or webrick) and Perl CGI; run in the repository:

```sh
git instaweb --httpd=lighttpd --local
git instaweb --browser=firefox
git instaweb --httpd=lighttpd --stop
```

It listens on port 1234; `--local` binds to 127.0.0.1 only.

## Server install

```sh
sudo apt-get install gitweb
```

In `/etc/gitweb.conf`:

```perl
$projectroot = "/srv/git";
```

Apache virtual host:

```text
Alias /gitweb /usr/share/gitweb
<Directory /usr/share/gitweb>
    Options +ExecCGI +FollowSymLinks
    AddHandler cgi-script .cgi
    DirectoryIndex gitweb.cgi
</Directory>
```

## Without a server

```bash
git log --oneline --graph --all -20
git show --stat HEAD
```

## Safety rules

- Everything under `$projectroot` becomes readable: serve only what may be public, or add authentication.
- Installing packages and opening ports need approval.

## Fixes

- `lighttpd not found`: install it or pass another `--httpd`. Git for Windows has no web server for instaweb.
- Page downloads `gitweb.cgi` instead of running it: enable the CGI module.
- `404 - No projects found`: wrong `$projectroot` or file permissions.

## Related skills

- `git-smart-http` - Smart HTTP
- `git-installing-git` - Installing Git
- `git-getting-git-on-a-server` - Getting Git on a Server
- `git-setting-up-the-server` - Setting Up the Server

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 125-127, CC BY-NC-SA 3.0._
