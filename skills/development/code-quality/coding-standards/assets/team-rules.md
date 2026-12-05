# Team coding rules

Copy to `CODING_RULES.md` in the project root and keep only what differs from the published standards.
One rule per line, with the reason. Delete the examples.

## All languages

- Example: every change that fixes a bug names the ticket in the test name (traceability).

## Python

- Example: line length 100 (matches the existing code).

## Kotlin

- Example: no `!!` outside tests (crashes in the field).

## Java

- Example: 4-space indent, because the platform code around ours uses it.

## TypeScript

- Example: no default exports (renames stay searchable).

## Exceptions

| Path | Rule not applied | Reason | Owner |
|---|---|---|---|
| `third_party/` | all | vendored code | team lead |
