---
name: git-an-example-git-enforced-policy
description: "Enforce commit-message format, file ACLs and push rules with git hook scripts. Use when handling a team commit or push policy."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "An Example Git-Enforced Policy"
  category: git-customization
  source: "Pro Git, 2nd edition"
  pages: "363-372"
---

# An Example Git-Enforced Policy

Enforce commit message format and file rules with hooks. Client hooks help developers; only **server** hooks (or hosting branch rules) really enforce.

## Client: require a ticket ID

```bash
cat > .git/hooks/commit-msg <<'EOF'
#!/bin/sh
if ! head -n1 "$1" | grep -qE '^[A-Z]+-[0-9]+: .+'; then
    echo "commit message must start with a ticket ID, like ABC-123: text" >&2
    exit 1
fi
EOF
chmod +x .git/hooks/commit-msg
git commit --allow-empty -m "ABC-1: allowed"
git commit --allow-empty -m "bad message"    # fails
```

## Server: check every pushed commit

`update` runs once per pushed ref, with ref name, old and new hash.

```bash
cat > ../origin.git/hooks/update <<'EOF'
#!/bin/sh
ref=$1 old=$2 new=$3
case "$new" in *[!0]*) ;; *) exit 0 ;; esac        # deleting a ref
case "$old" in
    *[!0]*) range="$old..$new" ;;
    *)      range="$new --not --all" ;;
esac
for c in $(git rev-list $range); do
    if ! git log -1 --format=%s "$c" | grep -qE '^[A-Z]+-[0-9]+: '; then
        echo "rejected $c: no ticket ID" >&2
        exit 1
    fi
    if git diff-tree -r --name-only --no-commit-id "$c" | grep -q '^secrets/'; then
        echo "rejected $c: secrets/ is protected" >&2
        exit 1
    fi
done
EOF
chmod +x ../origin.git/hooks/update
git commit --allow-empty -qm "ABC-2: good"
git push origin main
git commit --allow-empty -qm "no ticket"
git push origin main    # fails
```

Add per-user rules by testing `$USER` (or the variable your server sets) before the path check.

## Safety rules

- Installing server hooks affects every user: show the script and ask.
- Test with a push that should pass and one that should fail.

## Fixes

- Hook ignored: not executable, wrong name, or `core.hooksPath` points elsewhere.
- `cannot exec`: Windows line endings in the script; save with LF.
- Bypass: users can skip client hooks with `--no-verify`.
- Commits already rejected: reword with `git rebase -i`, then push again.

## Related skills

- `git-hooks` - Git Hooks
- `git-configuration` - Git Configuration
- `git-as-a-client` - Git as a Client
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 363-372, CC BY-NC-SA 3.0._
