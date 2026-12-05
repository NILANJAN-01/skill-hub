---
name: git-credential-storage
description: "Stop git asking for passwords: credential helpers and Git Credential Manager. Use when git prompts on every push or pull."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Credential Storage"
  category: git-collaboration
  source: "Pro Git, 2nd edition"
  pages: "336-341"
---

# Credential Storage

HTTPS remotes need a password or token; a **credential helper** remembers it. SSH remotes use keys instead.

## Check

```bash
git config --show-origin --get-all credential.helper || echo "no helper configured"
git remote -v
```

## Pick a helper

| Helper | Stores | Platform |
|---|---|---|
| `manager` (Git Credential Manager) | OS secure storage, browser sign-in | Windows (bundled), macOS, Linux |
| `osxkeychain` | Keychain | macOS |
| `libsecret` | desktop keyring | Linux (needs building or a package) |
| `cache --timeout=3600` | memory only | macOS, Linux |
| `store` | **plain text** file | avoid |

```bash
git config --global credential.helper 'cache --timeout=3600'
git config --global credential.https://example.com.username myuser
git config --global credential.useHttpPath true
git config --global --get-regexp '^credential\.'
```

## Replace a stale password

```sh
printf 'protocol=https\nhost=github.com\n\n' | git credential reject
git fetch     # asks again
```

## Safety rules

- Never print, log or commit passwords or tokens, and never put them in a remote URL. `git credential fill` prints the secret: do not run it for the user.
- Use access tokens with the least scope and an expiry; revoke any that leaked.
- Ask before changing the global helper.

## Fixes

- Asked every time: no helper configured, or the remote is not the host the credential was saved for.
- `Authentication failed`: stale entry (reject it) or a password where a token is required.
- CI or scripts: set `GIT_TERMINAL_PROMPT=0` so git fails instead of hanging.
- `terminal prompts disabled`: no helper could supply a credential.

## Related skills

- `git-configuration` - Git Configuration
- `git-the-protocols` - The Protocols
- `git-objects` - Git Objects
- `git-environment-variables` - Environment Variables

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 336-341, CC BY-NC-SA 3.0._
