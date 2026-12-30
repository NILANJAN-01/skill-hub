# Submodules

A submodule records one commit of another repository inside yours.

## Add and clone

```bash
git submodule add ../lib.git lib
git status
git commit -m "Add lib submodule"
git submodule status
```

```sh
git clone --recurse-submodules URL
git submodule update --init --recursive     # after a plain clone
```

## Update

```bash
git submodule add ../lib.git lib
git commit -qm "Add lib"
git submodule update --remote --merge
git diff --submodule
git submodule foreach 'git status -s'
git submodule sync --recursive
git config submodule.recurse true
```

With `submodule.recurse` set, `pull` and `switch` update submodules too. `--remote` moves to the newest upstream commit; commit the new pointer in the main repository. Without it, `update` checks out the recorded commit.

## Change code inside a submodule

It is usually in detached HEAD, so switch to a branch first, commit, **push the submodule**, then commit the pointer.

```sh
cd lib && git switch main
git commit -am "Fix" && git push
cd .. && git add lib && git commit -m "Bump lib"
git push --recurse-submodules=check
```

`--recurse-submodules=on-demand` pushes submodules for you.

## Remove

```bash
git submodule add ../lib.git lib
git commit -qm "Add lib"
git submodule deinit -f lib
git rm -f lib
rm -rf .git/modules/lib
git commit -m "Remove lib"
```

## Safety rules

- `update` can move the submodule away from unpushed commits: check `git submodule foreach 'git status -sb'` first.
- Ask before `deinit -f`, `rm -rf` or `clean -ffdx`.

## Fixes

- Empty folder: `git submodule update --init --recursive`.
- `transport 'file' not allowed`: local-path submodules need `protocol.file.allow=always`; enable only for trusted sources.
- `not our ref` / `did not contain`: the recorded commit was never pushed.
- Pointer conflict on merge: check out the wanted commit inside the submodule, `git add PATH`.
- URL changed in `.gitmodules`: `git submodule sync --recursive`, then update.

## Related skills

- `git-branching` (advanced-merging) - Advanced Merging
- `git-collaboration` (distributed-git-contributing-to-a-project) - Contributing to a Project
- `git-getting-started` (recording-changes-to-the-repository) - Recording Changes to the Repository
- `git-integrations` (as-a-client) - Git as a Client

More detail, only when this page is not enough: [playbook.md](playbook.md) (concepts and walk-throughs from the book) and [source-text.md](source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 304-324, CC BY-NC-SA 3.0._
