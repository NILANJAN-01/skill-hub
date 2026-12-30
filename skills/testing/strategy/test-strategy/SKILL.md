---
name: test-strategy
description: "Plan what to test and why for a feature, release or product: rank risks, choose the cheapest test level that catches each one, derive cases with boundary, decision-table and state techniques, and trace them to requirements. Use when writing a test plan, test cases or a regression scope, or asking what to test, for any domain."
license: MIT
compatibility: Works with any agent, language and test framework. The trace command needs Python 3.8+ and the spec-writing skill.
metadata:
  title: "Test strategy: what to test, where and why"
  category: spec-driven-tools
  requires: spec-writing
---

# Test strategy

**The failure this prevents:** hundreds of tests around the easy parts, and none where a failure would hurt.

## When to use

- A test plan, test cases or acceptance tests are needed from a spec, story or existing product.
- Choosing what to run again for a release, or what to automate first.

## When NOT to use

- Writing the code of tests already chosen: the `*-test-authoring` skills, `python-unit-test`, `kotlin-unit-test` or `rest-api-testing`.
- Explaining a failed run: `bug-diagnosis` or the framework's debug skill.

## Procedure

1. **Collect what "right" means:** the spec, rules, a standard, an older version, a domain expert. Where nothing says what is right, raise a question. Do not copy the current behaviour and call it expected.
2. **List the risks** as sentences: *because of X, Y could happen, which would hurt Z*. Score likelihood and damage as high, medium or low. Take likelihood from evidence: changed code, past defects, complex logic, new people. Use the matching `domain-profiles` page.
3. **Give each risk the cheapest level that would really catch it:**

   | Level | Good for | Poor for |
   |---|---|---|
   | Unit | Rules, calculations, limits | Wiring, configuration |
   | Component or API | Contracts, permissions, error handling | Look and feel |
   | End to end | The few journeys that must never break | Every combination |
   | On real hardware | Timing, sensors, power, drivers | Fast feedback |
   | Person exploring | Surprises, usability, "does this make sense?" | Repeating the same check |

4. **Derive cases by technique, not by inspiration.** Pick what fits: [references/techniques.md](references/techniques.md). Give each case real input and expected values, and the requirement ID.
5. **Cut.** For each case ask which defect only this one would find. Remove duplicates. State what you will *not* test, and why; the user must be able to disagree.
6. **Write the plan** from [assets/test-plan.md](assets/test-plan.md): one or two pages.
7. **Agree it** with whoever accepts the risk, then automate in risk order.
8. **Trace** when tests exist:
   ```bash
   python ../spec-writing/scripts/spec.py trace docs/specs/<name>/spec.md --tests tests
   ```
   Use the script's full path.

**Finished when:** every high risk has a test or a named person who accepted it, and the "not tested" list has been read.

## Choosing a regression scope

Start from what changed: the changed code, its callers, and the data it writes. Add the journeys that must never break, and areas where defects cluster. Leave the rest to the nightly run, and say so.

## Rules for the agent

- Never report a test as passed unless you ran it and have the output.
- Coverage shows what was *executed*, not what was *checked*. Do not present it as proof of quality.
- Use made-up data. Ask before testing against a shared or production system.
