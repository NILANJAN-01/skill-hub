# Smart HTTP

Serve git over HTTP(S) with the bundled `git http-backend` CGI, with authentication handled by the web server.

## Apache

```sh
sudo apt-get install apache2 apache2-utils
sudo a2enmod cgi alias env auth_basic
```

```text
SetEnv GIT_PROJECT_ROOT /srv/git
SetEnv GIT_HTTP_EXPORT_ALL
ScriptAlias /git/ /usr/lib/git-core/git-http-backend/

<LocationMatch "^/git/">
    AuthType Basic
    AuthName "Git"
    AuthUserFile /srv/git/.htpasswd
    Require valid-user
</LocationMatch>
```

```sh
sudo htpasswd -c /srv/git/.htpasswd alice     # -c only the first time: it overwrites
sudo chown -R www-data:www-data /srv/git
sudo systemctl reload apache2
git clone https://server/git/project.git
```

## Push

Push is allowed for authenticated users. To control it per repository:

```bash
git -C ../origin.git config http.receivepack true
git -C ../origin.git config --get http.receivepack
git --exec-path
```

## Safety rules

- Use HTTPS only: Basic authentication over HTTP exposes passwords.
- `GIT_HTTP_EXPORT_ALL` publishes every repository under the root.
- Never enable anonymous push.

## Fixes

- `403 Forbidden` on push: user not authenticated or `http.receivepack` false.
- `404`: wrong `GIT_PROJECT_ROOT` or missing `git-daemon-export-ok`.
- `500`: file ownership; read the Apache error log.
- Large push fails: raise the proxy body size limit.

## Related skills

- [gitweb](../gitweb/guide.md) - GitWeb
- [the-protocols](../the-protocols/guide.md) - The Protocols
- [daemon](../daemon/guide.md) - Git Daemon
- [getting-git-on-a-server](../getting-git-on-a-server/guide.md) - Getting Git on a Server

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 123-125, CC BY-NC-SA 3.0._
