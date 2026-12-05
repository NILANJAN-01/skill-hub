---
name: git-bundling
description: "Move git history in one file with git bundle, no network. Use when you need to share a repository offline."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Bundling"
  category: git-power-tools
  source: "Pro Git, 2nd edition"
  pages: "324-328"
---

# Bundling

A bundle is one file holding commits and refs; use it when no network connection between repositories exists.

## Create and verify

```bash
git bundle create ../repo.bundle HEAD main
git bundle verify ../repo.bundle
git bundle list-heads ../repo.bundle
git bundle create ../all.bundle --all
```

## Use on the other side

```bash
git bundle create ../repo.bundle HEAD main
git clone ../repo.bundle ../from-bundle
git -C ../from-bundle log --oneline -3
git fetch ../repo.bundle main:from-bundle
git log --oneline -1 from-bundle
```

## Send only new commits

```bash
git bundle create ../update.bundle v1.0..main
git bundle verify ../update.bundle
git fetch ../update.bundle main:incoming
```

The receiver must already have the base (`v1.0` here). After sending, mark the point with a tag such as `git tag -f last-bundle main`, then bundle `last-bundle..main` next time.

## Rules and fixes

- Name refs (`main`, `HEAD`) on the command line; a bare commit hash is not a ref.
- Include `HEAD` if the bundle will be cloned, otherwise clone with `-b main`.
- `Refusing to create empty bundle`: the range has no commits.
- `Repository lacks these prerequisite commits`: bundle from an older base.
- A bundle contains full history for its range, including any secrets in it.

## Related skills

- `git-distributed-git-contributing-to-a-project` - Contributing to a Project
- `git-working-with-remotes` - Working with Remotes
- `git-distributed-git-maintaining-a-project` - Maintaining a Project
- `git-remote-branches` - Remote Branches

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 324-328, CC BY-NC-SA 3.0._
