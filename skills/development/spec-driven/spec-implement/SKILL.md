---
name: spec-implement
description: "Build one feature or task test-first: agree what is tested, write a failing test for each acceptance criterion, write the least code that passes, and prove it before claiming done. Use when implementing a feature, building from a spec or ticket, adding an endpoint, screen or service, or when the user asks for TDD."
license: MIT
compatibility: Works with any agent, language and test framework. Needs permission to run the project's tests.
metadata:
  title: "Implement from a spec: one tested slice at a time"
  category: spec-driven-tools
---

# Implement from a spec

**The failure this prevents:** a large change that "should work", with tests written afterwards that repeat the code and can never fail.

## When to use

- A task from `spec-to-tasks`, a ticket, or a clear feature request.

## When NOT to use

- The expected behaviour is unclear: `clarify-requirements`.
- Something that used to work is broken: `bug-diagnosis`.
- A throwaway experiment. Say it is one, and do not merge it.

## Procedure

1. **Start clean.** Run the tests before changing anything. If they already fail, report it: you need to know which failures are yours.
2. **Read** the requirement, the code around the change, its callers and one similar feature. Follow what the project already does, even where you would choose differently.
3. **Name the test points.** Say in one or two lines where you will test, for example "through the HTTP endpoint, with the payment provider faked". Test through the interface callers use, not private helpers. If this is a public interface or a hard-to-change choice, get the user's agreement first.
4. **One criterion at a time:**
   1. Write one test for one acceptance criterion. Take the expected value from the spec, never from the code. Put the ID in the name or a comment: `test_REQ_001_1_rejects_over_limit`.
   2. **Run it and watch it fail for the right reason.** A missing import is not the right reason. A test that passes at once tests nothing new.
   3. Write the least code that makes it pass.
   4. Run the nearby tests. Repeat.
5. **Then the failure cases.** Every `IF ... THEN ...` in the spec gets a test. Agents skip these most often.
6. **Tidy while green.** Improve names, remove duplication, keep behaviour. No new features here.
7. **Prove it.** Run the task's "Done when" command, then all tests and lint. Use the feature once the way a person would: open the page, call the endpoint, run it on the device.
8. **Tick the task** in `tasks.md` (`- [x]`), only this one, and update any document the change made untrue. If the spec was wrong, change it openly and ask for approval. Do not quietly build something else.

**Finished when:** you can show the command, its passing output, and the criteria it covers, and the task is ticked. "It should work" is not finished.

## Tests worth keeping

| Weak test | Why it fails you | Instead |
|---|---|---|
| Expected value computed the way the code computes it | Both are wrong together | A literal from the spec or worked out by hand |
| Checks that an internal function was called | Breaks on refactor, misses real bugs | Check the result a caller sees |
| A fake that does what the real service never would | Passes against fiction | Copy the fake's behaviour from a recorded response or the service's docs |
| All tests written first | You test what you imagined | One test, one piece of code, repeat |

Framework details: `pytest-test-authoring`, `junit-test-authoring`, `playwright-test-authoring`, `cypress-test-authoring`, `robotframework-test-authoring`, `uiautomator-test-authoring`.

## Stop and ask when

- The same test still fails after three different attempts. Report what you tried and what you learned.
- The task needs a new dependency, a schema change, or a change to a public interface that the spec does not mention.
- Making a test pass would mean weakening or deleting another test. Never do that silently.
