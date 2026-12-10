# Rules: what each finding means and how to fix it

Safe rules change only comments, so they can be applied without asking. Risky rules change code, so they need the user's approval and a test run.

## Safe

### missing-doc
A public function or class has no doc comment. Private items, constructors, overrides and dunder methods are not checked.

Fix: write what a caller needs and cannot see in the signature:
- **purpose** in one sentence: what it gives the caller, not how it works;
- **inputs**: units, ranges, allowed `null`/`None`, ownership;
- **result**, including the empty or failure case;
- **side effects**: writes, network calls, mutation of arguments;
- **errors** it raises or returns.

Use the project's style (Google, reST or NumPy docstrings; KDoc; Javadoc; JSDoc/TSDoc). Do not restate the name or the types.

```python
def total(self, include_tax=False):
    """Sum of the item prices in cents, minus 250 when it exceeds 5000.

    Args:
        include_tax: add VAT at TAX_RATE and round to whole cents.
    """
```

### name-only-doc
The doc summary only repeats the name ("Add.", "Gets the user."). Rewrite it as for `missing-doc`.

### stale-param / missing-param
The doc describes a parameter that no longer exists, or lists some parameters but not all. A stale doc is worse than none, so fix it first. Remove the stale entry or rename it, then add the missing ones.

### comment-repeats-code
A line comment only restates the line under it (`# add price to prices`). Delete it, or replace it with the reason (`# prices stay unsorted: the receipt keeps scan order`). Keep comments that explain *why*, a workaround, a unit or a non-obvious constraint.

## Risky

Before each one, show the user the fix and its callers (from the call map). Apply only after approval, then run the tests.

### long-function (default: more than 40 code lines)
Blank lines, comments and the docstring are not counted. Fix by extracting a step a reader can understand without the rest, with its own name and doc. Do not split into pieces that must always be called in a fixed order. If the function is a long but flat sequence (a table, a mapping, a CLI parser), skip the finding and say why.

### deep-nesting (default: deeper than 3)
Python counts `if`/`for`/`while`/`with`/`try`/`match` blocks (an `elif` stays at its `if`'s depth). Other languages count braces that open a control block (`if`, `for`, `while`, `when`, `switch`, `try`, `catch`, `else`); lambdas and object literals do not count. Fix with guard clauses (`if not x: return`), early `continue`, or extracting the inner loop into a named function.

### many-params (default: more than 5)
Group parameters that travel together into a value object, or give rarely changed ones defaults. Update every call site.

### flag-param
A boolean parameter (`total(true)`) hides what the call does. Fix with two well-named functions, an enum, or a keyword-only/named argument (`total(include_tax=True)`). In Python it is reported only when some caller passes a bare `True`/`False`; passing it by keyword reads well. A setter's single boolean (`set_enabled(on)`) is never reported. In a public API the fix changes callers, so it is often a deliberate skip.

### vague-name
A function, parameter or variable is named `data`, `tmp`, `process`, `handle`, `helper`, `info`, `obj`, or the same with a number on the end. Rename it after what it holds or does (`prices_above(floor)`), and update every reference. Search for the old name in strings, config and other repositories before renaming anything public.

### magic-number
A literal other than 0, 1 and 2 appears in a function body. Move it to a named constant (`FREE_SHIPPING_FROM_CENTS = 5000`) or explain it in a comment if it is self-evident in context (a percent's 100). Upper-case constant assignments are never flagged.

## Call map confidence

| Label | Meaning | What to do |
|---|---|---|
| `exact` | Python, parsed, one definition with that name in the project | Trust it |
| `best effort (N definitions named X)` | Several functions share the name; calls to any of them are listed | Check which ones call this one |
| `best effort (read by pattern)` | Kotlin, Java, TS or JS | Confirm with a text search before renaming |
| `best effort (common name ...)` | The name is also a built-in or library method | Expect unrelated call sites |

"No callers found" means an entry point, a framework callback, a call by reflection, or dead code. Say which in the reviewer guide if you can tell.
