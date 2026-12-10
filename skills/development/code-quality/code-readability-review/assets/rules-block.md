## Code readability rules (apply to every code change)

Goal: a human reviewer can understand every change without asking. Working code is not enough.

**While writing code**
1. Every class and every public function or method gets a doc comment, written together with the code: what it does for the caller, each parameter (units, limits, whether it may be empty or null), the result, side effects and errors. Use the project's doc style. Never just restate the name.
2. Inside functions, comment *why* (a reason, a constraint, a workaround), never *what* the next line does.
3. Names say what a thing holds or does. Avoid `data`, `tmp`, `info`, `obj`, `res`, `helper`, `process`, `handle`. Booleans read as questions (`is_paid`, `hasItems`).
4. Keep functions short and flat: at most about 40 code lines, nesting at most 3 levels, at most 5 parameters. Use guard clauses and extract named steps.
5. No bare `true`/`false` arguments that switch behaviour: use two functions, an enum or a named argument. No unexplained numbers: use named constants.
6. Follow how this project already names, documents and structures code.

**Before finishing**
- Run `{check}`. Fix every `safe` finding. Fix each `risky` finding, or say in your summary why it stays.
- In your summary, for each changed function: what it does, why it changed, and who calls it (the scan's call map lists them).
- For a full review with a reviewer guide, use the `code-readability-review` skill if it is installed.
