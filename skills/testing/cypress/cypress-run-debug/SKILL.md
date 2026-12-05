---
name: cypress-run-debug
description: "Run Cypress and explain failures from JUnit reports: timeouts, missing elements, unmatched intercepts, removed APIs, crashes, with CI setup. Use when Cypress tests fail, are flaky, or must run in GitHub Actions or other CI."
license: MIT
compatibility: Cypress 16 needs Node.js 22, 24 or 26+. The report script needs Python 3.8+ (standard library only).
metadata:
  title: "Cypress run and debug"
  category: cypress-tools
---

# Cypress run and debug

Written for Cypress 16 (checked with 16.5.0). `scripts/` and `references/` are inside this skill's folder.

## When to use

- A Cypress run failed locally or in CI.
- Tests pass sometimes and fail sometimes.
- Cypress has to run in CI with usable reports.

## When NOT to use

- Writing or restructuring tests: `cypress-test-authoring`.
- Generic JUnit XML from Java builds: `junit-run-reports`.

## Procedure

1. **Run with a JUnit report** (one file per spec):
   ```bash
   npx cypress run --reporter junit --reporter-options "mochaFile=results/junit-[hash].xml"
   ```
2. **Explain the failures:**
   ```bash
   python scripts/cy_results.py results/
   ```
   It groups failures by kind, gives spec and line, what to check, and a rerun command. Empty the folder before each run, or old reports are counted again.
3. **Look at the evidence:** the screenshot in `cypress/screenshots/`, then reproduce with `npx cypress open` (it shows each step).
4. **Decide:** application bug, test bug or environment. Say which, with the evidence.
5. **Fix and rerun** the failed specs, then the whole suite.

**Flaky?** Run the same spec several times (`--spec`). Look for fixed waits, shared state between tests and assertions made before the data arrived. Retries (`retries` in the config) hide the problem; use them only with a ticket to fix it.

**CI setup:** [references/ci.md](references/ci.md).

## Safety rules for the agent

- Running tests acts on a real application: confirm the target environment, and never run against production without a clear yes.
- Screenshots, videos and reports can contain personal data: do not upload them anywhere the user did not name.
- Do not make a test pass by deleting assertions, forcing actions or ignoring `uncaught:exception`.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `no test results read` | Check the reporter options and the folder |
| Only one report remains | Keep `[hash]` in `mochaFile` |
| Passes locally, fails in CI | Compare browser, viewport, base URL, data and timing |
| Cypress does not start in CI | Run `npx cypress verify`; on Linux install the system libraries listed in the Cypress docs |
