---
name: cypress-test-authoring
description: "Write and review Cypress 16 tests: selectors, retried assertions, network waits, sessions, secrets with cy.env, and a script that audits specs and removed APIs. Use when writing, fixing or reviewing Cypress tests or moving to Cypress 16."
license: MIT
compatibility: Cypress 16 needs Node.js 22, 24 or 26+. The audit script needs Python 3.8+ (standard library only).
metadata:
  title: "Cypress test authoring"
  category: cypress-tools
---

# Cypress test authoring

Written for Cypress 16 (checked with 16.5.0). `scripts/` and `references/` are inside this skill's folder.

## When to use

- Writing new end-to-end tests, or fixing slow and flaky ones.
- Reviewing a suite, or finding code that breaks on Cypress 16.

## When NOT to use

- A run has already failed and you have reports: `cypress-run-debug`.
- The project uses Playwright: the `playwright-*` skills.

## Rules for tests

1. **Select what a user or a test contract sees:** `cy.getByRole()` or `data-cy` attributes. Never styling classes or positions.
2. **Never sleep.** Assert with `.should()` (it retries), or `cy.intercept(...).as("x")` then `cy.wait("@x")`.
3. **Each test stands alone:** set state in `beforeEach` through the API or `cy.task()`, not through an earlier test. Reuse logins with `cy.session()`.
4. **Commands do not return values.** Use `.then()` or aliases; no `const el = cy.get(...)`, no `async` test bodies.
5. **Secrets:** `cy.env(["key"])`, type with `{ log: false }`. Public settings: `Cypress.expose("key")`.
6. **Visit paths**, with `baseUrl` in the config.

Examples and the Cypress 16 changes: [references/patterns.md](references/patterns.md).

## Procedure

1. Read `cypress.config.*`, the support file and two existing specs; follow their conventions.
2. Audit:
   ```bash
   python scripts/cy_audit.py .
   ```
   `error` means broken or hiding tests (`.only`, removed APIs); `warn` means likely flaky or unsafe. `--fail-on error` for CI.
3. Write or fix tests by the rules above.
4. Run the specs you touched: `npx cypress run --spec cypress/e2e/login.cy.js`. Report what you could not run.
5. A new test should fail when the behaviour is broken; check once.

## Safety rules for the agent

- Ask before installing Cypress or plugins, or changing the config.
- Point tests only at an environment the user named; never at production without their yes.
- Never commit secrets, `cypress.env.json`, screenshots or videos that show real data.
- Do not hide a failure with `force: true`, longer timeouts or retries without saying so.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Cypress.env()` was removed | `cy.env([...])` (async) or `Cypress.expose()` |
| `cy.exec()` was removed | Add a task in `setupNodeEvents`, call `cy.task()` |
| Element detached or page updated | Query again after the action; assert on the new state first |
| Test passes alone, fails in the suite | It depends on another test: set up its own state |
| Audit misses or over-reports | It reads by pattern; check the line yourself |
