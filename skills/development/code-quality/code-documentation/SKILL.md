---
name: code-documentation
description: "Document code and repos: doc comments for functions and classes (Python, Kotlin, Java, TypeScript), a checker for missing or stale docs, README and architecture notes. Use when asked to add comments, document code or a repo, or explain it."
license: MIT
compatibility: The checker needs Python 3.8+ (standard library only).
metadata:
  title: "Code documentation: comments, docstrings and repo docs"
  category: code-quality-tools
---

# Code documentation

Help the next reader use and change the code: say what the code cannot, and keep it true.

`scripts/` and `references/` are inside this skill's folder.

## When to use

- Writing new functions or classes: document them as you write.
- "Add comments", "document this file, module or repo", "what is undocumented?".
- Explaining unfamiliar code to someone who has to change it.

## When NOT to use

- Naming and the craft of a single hard comment: `obvious-code`.
- Generated diagrams or a repo health score: `repo-architecture`.
- Blog posts and other prose: `professional-writing`.

## Rules

1. Public modules, classes and functions get a doc comment. Private code only when it is not obvious.
2. Describe behaviour seen by the caller: purpose, inputs with units and limits, result, side effects, errors.
3. Inside a function, explain **why**. Never narrate the line below.
4. Do not repeat the name or the types.
5. Write only what you verified in the code, tests or callers. Unknown intent becomes a question to the user, not a guess in a comment.
6. When code changes, update its comments in the same change.

## Procedure: while writing code

1. Write the doc comment before the body; if it is hard to write, simplify the design.
2. Use the project's style, else [references/doc-formats.md](references/doc-formats.md).
3. Run the checker on the files you touched.

## Procedure: document existing code or a repo

1. **Measure.**
   ```bash
   python scripts/doc_audit.py src/
   ```
   It lists `stale-param` (the doc is wrong: fix first), `missing`, `name-only` and `missing-param`. `--json` for tools, `--max 0` for all, `--fail-under 80` for CI.
2. **Agree the scope** with the user when the list is long: public API and entry points first.
3. **Read** each item, its callers and tests, then write the comment.
4. **Repo level:** follow [references/repo-docs.md](references/repo-docs.md) for README, architecture notes and explanations.
5. **Verify:** rerun the checker, run the project's build and tests, and read the diff: only comments and docs may have changed.
6. **Report** what was documented, what was left, and your open questions.

The checker counts presence and parameter names, not truth or usefulness. Do not write filler to raise the percentage.

## Safety rules for the agent

- A documentation task changes no code. Report bugs you find; do not fix them unasked.
- Do not overwrite an existing README or comment without showing what will be replaced.
- Never put secrets, internal addresses or personal data in comments or docs.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Something is not listed (Kotlin, Java, TypeScript) | These are read by pattern; check unusual layouts by hand |
| `not read` | Fix the syntax error, or document that file by hand |
| Test files are skipped | Pass the file itself |
| Thousands of findings | Run it on one folder or on the changed files |
