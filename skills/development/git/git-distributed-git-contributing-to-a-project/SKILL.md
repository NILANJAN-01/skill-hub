---
name: git-distributed-git-contributing-to-a-project
description: "Contribute with plain git: commit guidelines, team workflows, patches by email. Use when you need to prepare commits or patches for upstream."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Contributing to a Project"
  category: git-collaboration
  source: "Pro Git, 2nd edition"
  pages: "135-156"
---

# Contributing to a Project

Prepare clean commits and hand them to a project without a hosting website.

## Commit well

```bash
git switch -c topic-fix
echo "fix" >> app.py
git diff --check
git add -p app.py <<'EOF'
y
EOF
git commit -m "Fix greeting for empty names" -m "An empty name produced a trailing space. Return a plain greeting instead."
git log --oneline main..
```

One logical change per commit; subject under about 50 characters, imperative mood; body says why.

## Shared repository

```bash
git switch feature
git fetch origin
git rebase origin/main
git push --force-with-lease origin feature
```

## Fork

```bash
git remote add myfork ../backup.git
git switch -c featureA origin/main
echo "a" > a.txt && git add a.txt && git commit -qm "Add a"
git push -u myfork featureA
git request-pull origin/main ../backup.git featureA
```

## Patches by email

```bash
git switch feature
git format-patch -M -o ../patches origin/main --cover-letter
git format-patch -1 -v2 -o ../patches2 HEAD
ls ../patches ../patches2
```

Sending needs SMTP settings (`git config sendemail.smtpserver ...`):

```sh
git send-email --to=list@example.com ../patches/*.patch
```

## Safety rules

- Read the project's contribution guide first (sign-off with `-s`, branch names, tests).
- Pushing, force-pushing and sending mail are public: confirm with the user.

## Fixes

- Push rejected (non-fast-forward): fetch, rebase or merge, push again.
- Patch has unrelated commits: base it on the upstream branch (`git rebase --onto origin/main OLD_BASE`).

## Related skills

- `git-distributed-git-maintaining-a-project` - Maintaining a Project
- `git-github-contributing-to-a-project` - Contributing to a Project
- `git-as-a-client` - Git as a Client
- `git-rebasing` - Rebasing

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 135-156, CC BY-NC-SA 3.0._
