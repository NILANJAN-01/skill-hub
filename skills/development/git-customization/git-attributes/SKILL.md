---
name: git-attributes
description: "Set per-file git behaviour in .gitattributes: binary files, diff filters, export-ignore. Use when handling .gitattributes questions."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Git Attributes"
  category: git-customization
  source: "Pro Git, 2nd edition"
  pages: "352-360"
---

# Git Attributes

`.gitattributes` sets behaviour per path. Commit it so everyone gets the same rules.

## Line endings and binaries

```bash
printf '* text=auto\n*.sh text eol=lf\n*.bat text eol=crlf\n*.png binary\n' > .gitattributes
git add .gitattributes
git add --renormalize .
git check-attr -a -- app.py
git ls-files --eol
git status -s
```

## Diffs and merges

```bash
printf '*.py diff=python\npackage-lock.json -diff\ndatabase.xml merge=ours\n' > .gitattributes
git config merge.ours.driver true
git check-attr diff merge -- app.py package-lock.json database.xml
```

`merge=ours` works only with that driver configured in each clone.

Readable diffs for binary formats use a converter, for example Word files:

```sh
echo '*.docx diff=word' >> .gitattributes
git config diff.word.textconv docx2txt-wrapper     # a script that prints text to stdout
```

## Archives

```bash
printf 'tests/ export-ignore\nVERSION export-subst\n' > .gitattributes
echo '$Format:%h %ad$' > VERSION
mkdir tests && echo t > tests/t.txt
git add . && git commit -qm "Archive rules"
git archive --prefix=demo/ -o ../demo.tar HEAD
tar -tf ../demo.tar
tar -xOf ../demo.tar demo/VERSION
```

## Filters

`filter=NAME` runs `filter.NAME.clean` on add and `.smudge` on checkout (Git LFS works this way). Filter commands are local config; never set one from an untrusted repository.

## Fixes

- Rules seem ignored: `git check-attr -a -- FILE`; later lines win.
- Every file shows modified after adding `text=auto`: commit the result of `git add --renormalize .` once.
- Private rules: `.git/info/attributes`.

## Related skills

- `git-configuration` - Git Configuration
- `git-advanced-merging` - Advanced Merging
- `git-recording-changes-to-the-repository` - Recording Changes to the Repository
- `git-distributed-git-maintaining-a-project` - Maintaining a Project

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 352-360, CC BY-NC-SA 3.0._
