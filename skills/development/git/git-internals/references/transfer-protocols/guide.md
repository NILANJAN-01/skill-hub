# Transfer Protocols

How data moves between repositories. Useful when debugging clone, fetch or push.

| Transport | Server side | Notes |
|---|---|---|
| smart (SSH, HTTP(S), `git://`) | `upload-pack` serves fetch, `receive-pack` accepts push | negotiates and sends only missing objects |
| dumb HTTP | plain files | needs `git update-server-info`; read-only, slow |

## Look at the exchange

```bash
git ls-remote origin
git ls-remote --symref origin HEAD
git -c protocol.version=2 ls-remote origin
GIT_TRACE_PACKET=1 git fetch origin 2>&1 | head -20
git upload-pack --advertise-refs ../origin.git | head -5
git -C ../origin.git update-server-info
cat ../origin.git/info/refs
```

## Debug a network problem

```sh
GIT_TRACE=1 GIT_TRACE_PACKET=1 git fetch
GIT_CURL_VERBOSE=1 git ls-remote https://host/repo.git
GIT_SSH_COMMAND="ssh -v" git ls-remote git@host:owner/repo.git
```

Verbose HTTP logs can include authorization headers: redact them before sharing.

## Fixes

- `early EOF`, `RPC failed`: try `git clone --depth 1`, then `git fetch --unshallow`; check proxy and `http.postBuffer` for large pushes.
- `the remote end hung up unexpectedly`: network or server limit; look at the server log.
- `dumb http transport does not support shallow capabilities`: the server is not running smart HTTP (see `git-collaboration` (smart-http)).

## Related skills

- `git-collaboration` (the-protocols) - The Protocols
- `git-power-tools` (bundling) - Bundling
- [references](../references/guide.md) - Git References
- `git-integrations` (as-a-client) - Git as a Client

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 441-446, CC BY-NC-SA 3.0._
