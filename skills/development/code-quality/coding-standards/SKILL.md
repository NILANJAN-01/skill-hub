---
name: coding-standards
description: "Professional coding standards for Python (PEP 8), Kotlin, Java and TypeScript (Google style). Use when writing or reviewing code, asked for coding guidelines, style guide, naming or conventions, or setting up formatters."
license: MIT
metadata:
  title: "Coding standards: Python, Kotlin, Java, TypeScript"
  category: code-quality-tools
---

# Coding standards: Python, Kotlin, Java, TypeScript

Write and review code to the published standard of its language, without fighting the project's own conventions.

## When to use

- Writing, refactoring or reviewing Python, Kotlin, Java or TypeScript.
- "Coding guidelines", "style guide", "naming convention", "set up a formatter".

## When NOT to use

- Only running linters or fixing their errors: `lint-checker`.
- Comments and names in depth: `obvious-code`. API and class design: `deep-modules`. Exceptions: `error-handling-design`.

## Which rule wins

1. What the user asked for.
2. The team's rules: `CODING_RULES.md` in the project root, if present.
3. The project's configs (`.editorconfig`, `pyproject.toml`, `eslint`, `checkstyle.xml`, ...) and other written rules.
4. The consistent style of the surrounding code.
5. The standard below.

Team rules adjust the standard without editing this skill; start from [assets/team-rules.md](assets/team-rules.md), and add it to a project only when asked. A team rule never switches off the safety rules below or the security rule. Where a team rule and a tool config disagree, follow the team rule and report the mismatch.

## Standards

Read only the reference for the language at hand; it has the rules, an example and tool configs.

| Language | Standard | Format and check | Indent / line | Reference |
|---|---|---|---|---|
| Python | PEP 8, PEP 257, type hints | ruff, mypy | 4 / 88 (PEP 8: 79, up to 99 by team choice) | [python.md](references/python.md) |
| Kotlin | Kotlin coding conventions; Android Kotlin style | ktlint, detekt | 4 / 100 (Android) | [kotlin.md](references/kotlin.md) |
| Java | Google Java Style | google-java-format, Checkstyle | 2 / 100 | [java.md](references/java.md) |
| TypeScript | Google TypeScript Style | Prettier, typescript-eslint, `strict` | formatter's (2 / 80) | [typescript.md](references/typescript.md) |

## Rules for every language

- **Names** say what a thing is or does; no `data2`, `tmp`, `Manager` without meaning. Booleans read as questions (`isReady`).
- **Functions** do one thing; prefer early returns to deep nesting; many parameters suggest a missing type.
- **Errors**: never swallow them; catch only what you can handle; keep the cause; messages say what failed and with which input.
- **Constants** replace unexplained numbers and strings.
- **Comments** explain why, not what; document public APIs; delete commented-out code.
- **Types**: declare them on public APIs; avoid escape hatches (`Any`, `any`, `!!`, `!`, raw types).
- **Resources** are closed by the language construct (`with`, `use`, try-with-resources, `finally`).
- **Security**: validate input at the boundary; parameterised queries, never string-built SQL or shell; no secrets in code or logs; least privilege. Check with `secrets-dependency-audit`.
- **Tests**: new behaviour and each fixed bug get a test.

## Procedure: writing code

1. Read the project's configs and two nearby files.
2. Open the language reference.
3. Write the code, then run the project's formatter, linter and tests. Report what you could not run.

## Procedure: reviewing code

1. Run the tools first (`lint-checker`); do not hand-report what a formatter fixes.
2. Check in this order: correctness, security, error handling, design, tests, naming and comments.
3. Report each finding as: severity (must fix / should fix / nit), `file:line`, the rule, why it matters, the fix. Say when something is only preference.

## Safety rules for the agent

- Do not reformat files you were not asked to change; propose a separate formatting commit.
- Ask before adding or replacing formatter or linter configs, or installing tools.
- Never silence a rule just to pass; if a suppression is right, scope it to the line and give the reason.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Standard and project disagree | Follow the project; mention it once |
| Formatter and linter fight | Let the formatter own layout; turn off the linter's layout rules |
| Huge number of findings in old code | Check only changed lines or files; clean up separately |
| Generated or vendored code flagged | Exclude it in the tool's config |
