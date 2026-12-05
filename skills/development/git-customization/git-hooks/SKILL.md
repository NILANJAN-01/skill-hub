---
name: git-hooks
description: "Write git hooks (pre-commit, commit-msg, pre-push, pre-receive). Use when you need to run a script automatically on commit, push or merge."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git Hooks"
  category: git-customization
  source: "Pro Git, 2nd edition"
  pages: "360-363"
---

# Git Hooks

Scripts in `.git/hooks/` (or `core.hooksPath`) that git runs on events. A non-zero exit stops `pre-*` and `commit-msg` hooks.

| Hook | When | Typical use |
|---|---|---|
| `pre-commit` | before the commit | lint, block secrets |
| `prepare-commit-msg` / `commit-msg` | message | prefill / validate |
| `pre-push` | before push | tests |
| `post-checkout`, `post-merge` | after | refresh dependencies |
| `pre-receive`, `update` | server, before accepting | enforce policy |
| `post-receive` | server, after | deploy, notify |

## Share hooks with the team

```bash
mkdir .githooks
cat > .githooks/pre-commit <<'EOF'
#!/bin/sh
git diff --cached --check || exit 1
if git diff --cached -U0 | grep -qE '^\+.*(BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16})'; then
    echo "possible secret in staged changes" >&2
    exit 1
fi
EOF
chmod +x .githooks/pre-commit
git config core.hooksPath .githooks
git add .githooks
git commit -m "Add pre-commit hook"
echo "trailing   " >> app.py
git commit -am "Should be blocked"    # fails
git add app.py
git hook run pre-commit    # fails
```

Each clone must run `git config core.hooksPath .githooks`. `git hook run` needs git 2.36.

## Safety rules

- Hooks run arbitrary code: read one before enabling it, and ask before installing.
- Keep an existing hook; chain it rather than overwrite.
- Do not use `--no-verify` to get past a failing hook without the user's agreement.

## Fixes

- Hook not running: not executable (`git update-index --chmod=+x FILE` on Windows), has a `.sample` suffix, or `core.hooksPath` points elsewhere.
- `bad interpreter` or `cannot exec`: CRLF line endings; add `.githooks/* text eol=lf` to `.gitattributes`.
- Test by hand: `git hook run HOOK`, or run the script with `sh -x`.

## Related skills

- `git-an-example-git-enforced-policy` - An Example Git-Enforced Policy
- `git-scripting-github` - Scripting GitHub
- `git-as-a-client` - Git as a Client
- `git-configuration` - Git Configuration

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 360-363, CC BY-NC-SA 3.0._
