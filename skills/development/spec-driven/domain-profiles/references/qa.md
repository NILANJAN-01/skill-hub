# QA and test teams moving to AI-driven work

## What changes for a tester

The scarce skill moves from writing test code to deciding **what would be dangerous to miss** and judging whether a test would notice. An agent writes fifty tests in minutes. Most risk is now in tests that look right and prove nothing.

| Work | Agent does | Person does |
|---|---|---|
| Requirements | Finds gaps, contradictions, untestable wording | Decides what is right |
| Test ideas | Lists cases from rules and boundaries | Adds experience, removes noise, ranks by risk |
| Automation | Writes and repairs tests in the project's style | Approves test points and expected values |
| Failures | Collects evidence, groups, suggests a cause | Confirms the cause, decides to release |
| Exploratory testing | Prepares data, takes notes | Explores |

## Settle first

- Where does the expected result come from? If the answer is "the current behaviour", say so in the test: it documents, it does not verify.
- Which failures would hurt most? Spend there.
- Who may change a failing test, and who reviews that change?
- What may be sent to an AI service? Test data often holds real people.

## Start in this order

1. **Failure triage.** Quick benefit, low risk: `android-failure-triage`, `playwright-debugging`, `cypress-run-debug`, `pytest-run-debug`, `robotframework-results`.
2. **Requirement review** before development starts: `spec-writing` with its `check` command.
3. **Traceability:** requirement IDs in test names, `spec.py trace` in CI.
4. **New automation,** one journey at a time, test points agreed first: the `*-test-authoring` skills.
5. **Migration** of old suites, last, with the old suite still running beside the new one.

## Rules that keep a suite honest

- See every new test fail once, by breaking the code or the expected value.
- An agent never weakens an assertion, adds a retry, raises a timeout or skips a test to get a green run without a person agreeing. This is the most common silent damage.
- No fixed sleeps. Wait for a condition.
- A flaky test has an owner and a date, or it is deleted.

## Evidence that it works

Compare before and after: defects found after release, time from failure to known cause, share of flaky runs, time to test a change. Number of tests is not a result.

## Not by an agent alone

Signing off a release, closing a defect as "not a bug", deleting or weakening tests, testing against production, load tests on shared systems.
