---
name: git-packfiles
description: "How git packs objects: loose vs packfiles, delta compression, git gc. Use when asked why .git is large or what .pack files are."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Packfiles"
  category: git-internals
  source: "Pro Git, 2nd edition"
  pages: "435-438"
---

# Packfiles

New objects are stored **loose**, one compressed file each. `git gc` combines them into **packfiles**, storing similar objects as deltas. Repack happens automatically and on push.

## Inspect

```bash
git count-objects -v
git gc -q
git count-objects -vH
ls .git/objects/pack
git verify-pack -v .git/objects/pack/*.idx | head -15
git rev-list --objects --all | head -5
```

In `verify-pack -v` the columns are hash, type, size, size in pack, offset; deltas add depth and base.

## Largest objects

```bash
git gc -q
git verify-pack -v .git/objects/pack/*.idx | grep -E ' (blob|tree|commit) ' | sort -k3 -nr | head -3
```

Map a hash to a path with `git rev-list --objects --all | grep HASH`.

## Repack

```bash
git repack -a -d -q
git prune-packed
git multi-pack-index write
git multi-pack-index verify
```

## Rules and fixes

- Why is `.git` large: big binaries in history; deleting the file later does not shrink it (see `git-maintenance-and-data-recovery`). For future binaries use Git LFS.
- `git gc --aggressive` is slow and rarely worth it.
- Corrupt pack: `git fsck --full`, then re-clone or fetch from a good copy. Do not delete packs by hand.
- `.keep` files stop a pack from being repacked.

## Related skills

- `git-objects` - Git Objects
- `git-maintenance-and-data-recovery` - Maintenance and Data Recovery
- `git-references` - Git References
- `git-branches-in-a-nutshell` - Branches in a Nutshell

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 435-438, CC BY-NC-SA 3.0._
