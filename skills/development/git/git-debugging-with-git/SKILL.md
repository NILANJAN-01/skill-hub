---
name: git-debugging-with-git
description: "Find which commit broke something with git blame and git bisect. Use when asked who changed a line or what introduced a bug."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Debugging with Git"
  category: git-power-tools
  source: "Pro Git, 2nd edition"
  pages: "301-304"
---

# Debugging with Git

## Who changed this line

```bash
git blame README.md
git blame -L 1,3 app.py
git blame -w -C app.py
git log -p -L1,2:app.py
git log -S'greet' --oneline
```

`-w` ignores whitespace; `-C` follows code moved between files. `git show HASH` explains a line. Skip bulk reformat commits with `--ignore-revs-file .git-blame-ignore-revs`.

## Find the commit that broke it: bisect

Manual:

```bash
git bisect start
git bisect bad HEAD
git bisect good v0.9
git bisect good
git bisect log
git bisect reset
```

Automatic, with a command that exits 0 when good, 1 when bad, 125 to skip:

```bash
git bisect start HEAD v0.9
git bisect run grep -q "def greet" app.py
git bisect reset
```

## Safety rules

- Bisect checks out old commits: start with a clean tree, always finish with `git bisect reset`.
- Keep the test script outside the repository, or it changes with each checkout.

## Fixes

- Marked one wrong: `git bisect log > log.txt`, delete the line, `git bisect reset`, `git bisect replay log.txt`.
- Commit does not build: `git bisect skip`.
- `bisect run` reports success on every commit: the script's exit code is wrong; run it by hand on a known-bad commit.
- Search words instead of lines: see `git-searching`.

## Related skills

- `git-searching` - Searching
- `git-as-a-client` - Git as a Client
- `git-advanced-merging` - Advanced Merging
- `git-recording-changes-to-the-repository` - Recording Changes to the Repository

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 301-304, CC BY-NC-SA 3.0._
