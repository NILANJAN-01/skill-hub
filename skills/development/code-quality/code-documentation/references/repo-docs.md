# Documenting a repository

Write for a developer on their first day. Every command and path must be checked against the repository.

## What to produce

| File | Answers | Keep it |
|---|---|---|
| `README.md` | What is this, how do I install, run and test it | One screen before the first working command |
| `ARCHITECTURE.md` | Main parts, how a request or action flows through them, where to change what | A diagram and a table; no file-by-file listing |
| `CONTRIBUTING.md` | How to make a change: branches, checks, review | Only what differs from common practice |
| Decision records | Why a surprising choice was made, and what was rejected | One short file per decision |
| Doc comments | What each public class and function promises | Next to the code |

## Order of work

1. Read the existing docs, build files, entry points and tests.
2. Run the documented setup and test commands, or mark each one "not run".
3. Draft `README.md`: purpose, requirements, install, run, test, layout.
4. Draft `ARCHITECTURE.md`: components, one or two traced flows with `file:line`, "to add X, change Y".
5. Add doc comments, starting with the entry points and the most imported modules.
6. List what you could not determine as open questions for the owner.

If the `repo-architecture` skill is installed it generates diagrams and call flows; `repo-learnings` writes a study
guide; `professional-writing` checks longer documents.

## Explaining unfamiliar code

Answer in this order: what it is for; inputs and outputs; the normal path step by step with `file:line`; error and
edge cases; who calls it; what you are unsure about. Check callers and tests before stating intent. Say "the code
does X" for what you read and "probably because Y" for what you infer.

## README skeleton

```markdown
# Name

One sentence: what it does and for whom.

## Requirements
## Install
## Run
## Test
## Layout
| Folder | Contents |
|---|---|
## Where to change things
## Known limits
```
