---
name: git-libgit2
description: "Use git from C, Ruby, .NET or Python through libgit2 bindings. Use when you need to embed git operations in an application."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Libgit2"
  category: git-integrations
  source: "Pro Git, 2nd edition"
  pages: "472-477"
---

# Libgit2

libgit2 is a C library for git operations, with bindings: pygit2 (Python), Rugged (Ruby), LibGit2Sharp (.NET), git2-rs (Rust).

For simple scripts, calling the `git` program with plumbing commands is often easier (`git-plumbing-and-porcelain`).

## Python (`pip install pygit2`)

```python
import pygit2

repo = pygit2.Repository(".")
commit = repo[repo.head.target]
print(repo.head.shorthand, commit.message)
print(commit.tree["README.md"].data.decode())
for c in repo.walk(repo.head.target, pygit2.enums.SortMode.TIME):
    print(str(c.id)[:7], c.message.splitlines()[0])
```

## C

```c
#include <git2.h>
#include <stdio.h>

int main(void) {
    git_libgit2_init();
    git_repository *repo = NULL;
    if (git_repository_open(&repo, ".") != 0) {
        fprintf(stderr, "%s\n", git_error_last()->message);
        return 1;
    }
    git_object *head = NULL;
    git_revparse_single(&head, repo, "HEAD^{commit}");
    puts(git_commit_message((git_commit *)head));
    git_object_free(head);
    git_repository_free(repo);
    git_libgit2_shutdown();
    return 0;
}
```

Build: `cc demo.c $(pkg-config --cflags --libs libgit2)`.

## .NET

```csharp
using var repo = new LibGit2Sharp.Repository(".");
Console.WriteLine(repo.Head.Tip.MessageShort);
```

## Rules and fixes

- Check every C return code and free every object.
- libgit2 does not run hooks and does not read all git config the same way.
- Network access needs credential callbacks; read secrets from the environment.
- Binding and library versions must match: reinstall the binding after upgrading libgit2.
- `repository is not owned by current user`: ownership check; add only trusted paths to `safe.directory`.

## Related skills

- `git-scripting-github` - Scripting GitHub
- `git-jgit` - JGit
- `git-getting-a-git-repository` - Getting a Git Repository
- `git-objects` - Git Objects

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 472-477, CC BY-NC-SA 3.0._
