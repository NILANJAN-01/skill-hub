---
name: git-environment-variables
description: "Git environment variables (GIT_DIR, GIT_EDITOR, GIT_SSH_COMMAND, GIT_TRACE). Use when handling a GIT_* variable or to trace git."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Environment Variables"
  category: git-customization
  source: "Pro Git, 2nd edition"
  pages: "453-458"
---

# Environment Variables

Environment variables override config. Set them for one command: `NAME=value git ...` (PowerShell: `$env:NAME="value"`).

| Variable | Effect |
|---|---|
| `GIT_DIR`, `GIT_WORK_TREE` | repository and files location |
| `GIT_INDEX_FILE` | alternative staging area |
| `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_AUTHOR_DATE` | author (`GIT_COMMITTER_*` too) |
| `GIT_EDITOR`, `GIT_SEQUENCE_EDITOR`, `GIT_PAGER` | programs used |
| `GIT_SSH_COMMAND` | ssh program and options |
| `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_NOSYSTEM` | isolate configuration |
| `GIT_TERMINAL_PROMPT=0` | fail instead of asking for a password |
| `GIT_CEILING_DIRECTORIES` | stop repository search |

## Examples

```bash
GIT_DIR="$PWD/.git" GIT_WORK_TREE="$PWD" git -C .. status -s
GIT_AUTHOR_DATE="2020-01-02T03:04:05Z" git commit --allow-empty -m "Dated"
git log -1 --format='%ad' --date=iso
GIT_INDEX_FILE=../tmp.index git read-tree HEAD
GIT_PAGER=cat git log -1 --oneline
git var GIT_EDITOR
GIT_CONFIG_GLOBAL=/dev/null git config --list --show-origin
```

## Tracing

```bash
GIT_TRACE=1 git status -s
GIT_TRACE_PERFORMANCE=1 git status -s 2>&1 | tail -3
GIT_TRACE="$PWD/../trace.log" git log -1 --oneline
GIT_TRACE_SETUP=1 git rev-parse --show-toplevel
```

```sh
GIT_SSH_COMMAND="ssh -i ~/.ssh/work_key -o IdentitiesOnly=yes" git fetch
```

## Rules and fixes

- Trace files and `GIT_CURL_VERBOSE` output may contain tokens: redact before sharing; trace file paths must be absolute.
- Git acts on the wrong repository: check for a leftover `GIT_DIR` (`env | grep ^GIT_`), common inside hooks. Unset it before touching another repository.
- Never disable TLS checks (`GIT_SSL_NO_VERIFY`) except for a one-off diagnosis the user approved.

## Related skills

- `git-configuration` - Git Configuration
- `git-first-time-git-setup` - First-Time Git Setup
- `git-credential-storage` - Credential Storage
- `git-as-a-client` - Git as a Client

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 453-458, CC BY-NC-SA 3.0._
