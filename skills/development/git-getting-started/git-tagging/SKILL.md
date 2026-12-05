---
name: git-tagging
description: "Create, list, push and delete git tags. Use when you need to tag a commit or mark a release version."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Tagging"
  category: git-getting-started
  source: "Pro Git, 2nd edition"
  pages: "61-66"
---

# Tagging

Tags mark fixed points such as releases. Prefer annotated tags: they record who, when and why.

## List and inspect

```bash
git tag
git tag -l "v1.*"
git tag -n --sort=-v:refname
git show v1.0 --stat
git describe --tags
```

## Create

```bash
git tag -a v1.1 -m "Release 1.1"
git tag v1.1-light
git tag -a v0.8 HEAD~2 -m "Tag an older commit"
git tag
```

## Push

Tags are not pushed by default.

```bash
git tag -a v1.1 -m "Release 1.1"
git push origin v1.1
git tag -a v1.2 -m "Release 1.2"
git push origin main --follow-tags
git ls-remote --tags origin
```

## Delete

```bash
git tag -d v0.9
git push origin --delete v0.9
```

## Work from a tag

```bash
git switch -c hotfix v1.0
```

`git switch --detach v1.0` only looks around; commits made there are lost unless you create a branch.

## Safety rules

- Do not move or delete a pushed tag without the user's agreement: others keep the old one. Prefer a new version.
- `git push --tags` also publishes private or experimental tags; push by name.

## Fixes

- `fatal: tag 'v1.0' already exists`: choose a new name; `git tag -f` only for unpushed tags.
- Tag missing for others: `git push origin TAG`; they run `git fetch --tags`.
- `would clobber existing tag` on fetch: the remote moved it; after checking, `git fetch --tags --force`.
- `No names found, cannot describe anything`: there are only lightweight tags (use `--tags`) or the clone is shallow.

## Related skills

- `git-references` - Git References
- `git-signing-your-work` - Signing Your Work
- `git-distributed-git-maintaining-a-project` - Maintaining a Project
- `git-remote-branches` - Remote Branches

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 61-66, CC BY-NC-SA 3.0._
