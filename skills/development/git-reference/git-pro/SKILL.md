---
name: git-pro
description: "Index of the Pro Git book, one reference per chapter. Use when a git question spans topics or no other git skill fits."
license: CC BY-NC-SA 3.0. Derived from "Pro Git" by Scott Chacon and Ben Straub. See THIRD_PARTY_NOTICES.md
metadata:
  title: "Pro Git (full reference)"
  category: git-reference
  source: "Pro Git, 2nd edition"
  pages: "1-501"
---

# Pro Git

Index of **Pro Git** (2nd edition). Most single topics have a dedicated `git-*` skill with tested commands; prefer that. Use this one when a question spans topics or needs the book's explanation.

## How to use

1. Match the question to a chapter below and read only that `references/` file.
2. The references are extracted book text: confirm any command with `git COMMAND -h` before running it.
3. Cite the chapter and pages when helpful.

## Section index

| Section | Pages | Topics |
|---|---|---|
| [Introduction](references/introduction.md) | 14-15 | vcss, svn, enforce, life, appendix, technical |
| [Getting Started](references/getting-started.md) | 16-31 | About Version Control, A Short History of Git, What is Git?, The Command Line, Installing Git, First-Time Git Setup |
| [Git Basics](references/git-basics.md) | 32-68 | Getting a Git Repository, Recording Changes to the Repository, Viewing the Commit History, Undoing Things, Working with Remotes, Tagging |
| [Git Branching](references/git-branching.md) | 69-110 | Branches in a Nutshell, Basic Branching and Merging, Branch Management, Branching Workflows, Remote Branches, Rebasing |
| [Git on the Server](references/git-on-the-server.md) | 111-131 | The Protocols, Getting Git on a Server, Generating Your SSH Public Key, Setting Up the Server, Git Daemon, Smart HTTP |
| [Distributed Git](references/distributed-git.md) | 132-171 | Distributed Workflows, Contributing to a Project, Maintaining a Project, Summary |
| [GitHub](references/github.md) | 172-223 | Account Setup and Configuration, Contributing to a Project, Maintaining a Project, Managing an organization, Scripting GitHub, Summary |
| [Git Tools](references/git-tools.md) | 224-341 | Revision Selection, Interactive Staging, Stashing and Cleaning, Signing Your Work, Searching, Rewriting History |
| [Customizing Git](references/customizing-git.md) | 342-372 | Git Configuration, Git Attributes, Git Hooks, An Example Git-Enforced Policy, Summary |
| [Git and Other Systems](references/git-and-other-systems.md) | 373-419 | Git as a Client, Migrating to Git, Summary |
| [Git Internals](references/git-internals.md) | 420-458 | Plumbing and Porcelain, Git Objects, Git References, Packfiles, The Refspec, Transfer Protocols |
| [Appendix A: Git in Other Environments](references/appendix-a-git-in-other-environments.md) | 459-471 | Graphical Interfaces, Git in Visual Studio, Git in Visual Studio Code, Git in IntelliJ / PyCharm / WebStorm / PhpStorm / RubyMine, Git in Sublime Text, Git in Bash |
| [Appendix B: Embedding Git in your Applications](references/appendix-b-embedding-git-in-your-applications.md) | 472-483 | Command-line Git, Libgit2, JGit, go-git, Dulwich |
| [Appendix C: Git Commands](references/appendix-c-git-commands.md) | 484-498 | Setup and Config, Getting and Creating Projects, Basic Snapshotting, Branching and Merging, Sharing and Updating Projects, Inspection and Comparison |

## Everyday commands

```bash
git status -sb
git log --oneline --graph --decorate -10
git diff
git switch -c new-work
echo "change" >> app.py
git add app.py
git commit -m "Describe the change"
git switch main
git merge --no-edit new-work
git fetch origin
git remote -v
git tag
git reflog -5
```

## Safety rules

- Run `git status` first and say what will change.
- Ask before `reset --hard`, `clean -f`, force pushes, history rewrites and deleting branches.
- Undo a published commit with `git revert`; find lost commits with `git reflog`.

_Source: "Pro Git" by Scott Chacon and Ben Straub, CC BY-NC-SA 3.0._
