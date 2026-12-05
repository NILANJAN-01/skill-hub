---
name: git-jgit
description: "Use git from Java with the JGit library. Use when writing Java code that reads or changes a git repository."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "JGit"
  category: git-integrations
  source: "Pro Git, 2nd edition"
  pages: "477-480"
---

# JGit

JGit is a pure Java implementation of git: use it to embed git in JVM programs without a git install.

## Dependency

Maven coordinates `org.eclipse.jgit:org.eclipse.jgit`. Pick the current version from Maven Central; JGit 6 needs Java 11, JGit 7 needs Java 17.

```kotlin
dependencies { implementation("org.eclipse.jgit:org.eclipse.jgit:7.1.0.202411261347-r") }
```

## Porcelain API

```java
import org.eclipse.jgit.api.Git;
import org.eclipse.jgit.revwalk.RevCommit;
import java.io.File;

public class Demo {
    public static void main(String[] args) throws Exception {
        try (Git git = Git.open(new File("."))) {
            git.add().addFilepattern(".").call();
            git.commit().setMessage("Update").call();
            System.out.println(git.status().call().isClean());
            for (RevCommit c : git.log().setMaxCount(5).call()) {
                System.out.println(c.abbreviate(7).name() + " " + c.getShortMessage());
            }
        }
    }
}
```

## Clone with a token

```java
try (Git git = Git.cloneRepository()
        .setURI("https://example.com/repo.git")
        .setDirectory(new File("repo"))
        .setCredentialsProvider(new UsernamePasswordCredentialsProvider("token", System.getenv("GIT_TOKEN")))
        .call()) { }
```

## Low level

`Repository.resolve("HEAD^{tree}")`, `RevWalk`, `TreeWalk`, `ObjectLoader` (via `repository.open(id)`).

## Rules and fixes

- Close `Git`, `Repository` and walkers (try-with-resources) or files stay locked on Windows.
- Read tokens from the environment, never source.
- SSH needs the extra artifact `org.eclipse.jgit.ssh.apache`.
- `RepositoryNotFoundException`: `Git.open` needs the folder holding `.git`; search upward with `FileRepositoryBuilder().findGitDir(dir)`.
- Hooks, LFS and some config options behave differently from command-line git: test them.

## Related skills

- `git-libgit2` - Libgit2
- `git-as-a-client` - Git as a Client
- `git-scripting-github` - Scripting GitHub
- `git-plumbing-and-porcelain` - Plumbing and Porcelain

More detail, only when this page is not enough: [references/playbook.md](references/playbook.md) (concepts and walk-throughs from the book) and [references/source-text.md](references/source-text.md).

_Source: "Pro Git" by Scott Chacon and Ben Straub, pages 477-480, CC BY-NC-SA 3.0._
