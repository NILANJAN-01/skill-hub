---
name: git-distributed-git-maintaining-a-project
description: "Maintain a project with plain git: apply patches, review branches, cut releases. Use when integrating other people's work."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Maintaining a Project"
  category: git-collaboration
  source: "Pro Git, 2nd edition"
  pages: "156-171"
---

# Maintaining a Project

Review and integrate other people's work.

## Review a branch

```bash
git fetch origin
git log --oneline main..origin/feature
git diff --stat main...origin/feature
git merge-tree --write-tree --name-only main origin/feature
```

## Apply patches

```bash
git switch feature
git format-patch -o ../patches main
git switch -c review main
git apply --stat ../patches/*.patch
git apply --check ../patches/0001-*.patch
git am -3 ../patches/*.patch
git log --oneline main..
```

`git am` keeps the author and message; `git apply` only changes files. `apply --check` tests each patch against the current files, so a later patch in a series can fail it while `am` succeeds.

## Integrate

```bash
git merge --no-ff --no-edit feature
git reset --hard ORIG_HEAD
git cherry-pick main..feature
git log --oneline -3
```

## Release

```bash
git tag -a v1.1 -m "Release 1.1"
git describe --tags
git shortlog --no-merges main --not v1.0
git archive --prefix=demo-1.1/ -o ../demo-1.1.tar.gz v1.1
```

## Safety rules

- Review the diff before running or merging contributed code, including hooks and CI files.
- Pushing tags and releases is public: confirm first.

## Fixes

- `git am` stopped: fix files, `git add`, `git am --continue`; or `--abort` / `--skip`.
- `patch does not apply`: use `-3`, or apply on the commit it was made from (`--base` in `format-patch`).
- Cherry-pick conflict: resolve, then `git cherry-pick --continue` or `--abort`.
- `git merge-tree --write-tree` needs git 2.38.

## Related skills

- `git-distributed-git-contributing-to-a-project` - Contributing to a Project
- `git-github-maintaining-a-project` - Maintaining a Project
- `git-github-contributing-to-a-project` - Contributing to a Project
- `git-rebasing` - Rebasing

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 156-171, CC BY-NC-SA 3.0._
