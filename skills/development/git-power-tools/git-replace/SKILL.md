---
name: git-replace
description: "Swap one git object for another with git replace to graft history. Use when you need to join or split history without rewriting it."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Replace"
  category: git-power-tools
  source: "Pro Git, 2nd edition"
  pages: "328-336"
---

# Replace

`git replace` makes git use one object in place of another without rewriting anything. Typical use: join an old history to a new one.

## Replace a commit

```bash
git log --oneline -3
git commit-tree 'HEAD^{tree}' -p HEAD~2 -m "Squashed view of the last two commits" > ../new
git replace HEAD "$(cat ../new)"
git log --oneline -3
git replace -l
git --no-replace-objects log --oneline -3
git replace -d "$(git --no-replace-objects rev-parse HEAD)"
```

## Join two histories with grafts

```bash
git switch --orphan old-history
git commit --allow-empty -m "Old history tip"
git switch main
root=$(git rev-list --max-parents=0 main)
git replace --graft "$root" old-history
git log --oneline main
```

## Share replacements

They live in `refs/replace/` and are not pushed or fetched by default.

```bash
git replace --graft HEAD HEAD~2
git push origin 'refs/replace/*:refs/replace/*'
git fetch origin 'refs/replace/*:refs/replace/*'
```

## Rules and fixes

- Others see the original history until they fetch the replace refs: say so.
- To make it permanent, rewrite with `git filter-repo` (changes hashes; ask first).
- `replace ref already exists`: add `-f`, or delete it with `git replace -d`.
- Confusing results: compare with `git --no-replace-objects log`.

## Related skills

- `git-branches-in-a-nutshell` - Branches in a Nutshell
- `git-as-a-client` - Git as a Client
- `git-references` - Git References
- `git-objects` - Git Objects

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 328-336, CC BY-NC-SA 3.0._
