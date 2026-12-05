---
name: git-migrating-to-git
description: "Convert a Subversion, Mercurial or Perforce repository to git. Use when you need to import another VCS history."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Migrating to Git"
  category: git-integrations
  source: "Pro Git, 2nd edition"
  pages: "405-419"
---

# Migrating to Git

Convert another system's history to git. Work on copies; keep the old server read-only until the result is verified.

## Subversion

```sh
svn log --xml --quiet URL | grep author | sort -u | sed -E 's#.*<author>(.*)</author>.*#\1 = \1 <\1@example.com>#' > users.txt
git svn clone URL --authors-file=users.txt --no-metadata --prefix="" --stdlayout project
cd project
for t in $(git for-each-ref --format='%(refname:short)' refs/remotes/tags); do git tag "${t#tags/}" "$t" && git branch -D -r "$t"; done
for b in $(git for-each-ref --format='%(refname:short)' refs/remotes); do git branch "$b" "refs/remotes/$b" && git branch -D -r "$b"; done
for p in $(git for-each-ref --format='%(refname:short)' refs/heads | grep @); do git branch -D "$p"; done
git branch -d trunk
```

## Mercurial

```sh
git clone https://github.com/frej/fast-export.git
git init converted && cd converted
../fast-export/hg-fast-export.sh -r /path/to/hg-repo -A ../authors.map
git checkout HEAD
```

## Perforce

```sh
git p4 clone //depot/project@all project
git -C project log -2
```

## Any other source

Write a program that emits the `git fast-import` stream:

```bash
git init -q ../imported
printf 'commit refs/heads/main\ncommitter A <a@example.com> 1700000000 +0000\ndata 7\nImport\nM 100644 inline file.txt\ndata 3\nhi\n\n' | git -C ../imported fast-import --quiet
git -C ../imported log --oneline main
git -C ../imported show main:file.txt
```

## Verify and publish

```bash
git for-each-ref --format='%(refname:short)' refs/heads refs/tags
git shortlog -sne --all
git count-objects -vH
git push --all ../backup.git
git push --tags ../backup.git
```

## Rules and fixes

- Fix the author map **before** converting; changing it later rewrites history.
- Compare file contents of the main branch and each release with the old system.
- Pushing to the new server is public to the team: confirm first.
- `Author: x not defined`: add it to the map and run the clone again.
- Huge repository: remove large binaries with `git filter-repo` before the first push.

## Related skills

- `git-as-a-client` - Git as a Client
- `git-distributed-git-contributing-to-a-project` - Contributing to a Project
- `git-distributed-git-maintaining-a-project` - Maintaining a Project
- `git-configuration` - Git Configuration

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 405-419, CC BY-NC-SA 3.0._
