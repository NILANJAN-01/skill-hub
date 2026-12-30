---
name: change-review
description: "Review a diff, branch or pull request for real defects: does it do what was asked, what breaks, are the failure paths and tests sound, is it safe to release. Every finding needs a concrete failing case. Use when asked to review code, a PR or merge request, check AI-written changes, or verify a change against its spec."
license: MIT
compatibility: Needs git to read the change. Works with any agent, language and domain.
metadata:
  title: "Change review: defects and spec conformance"
  category: spec-driven-tools
---

# Change review

**The failure this prevents:** a review that lists ten style opinions and misses the one line that loses data.

## When to use

- Before merging any change, and especially one an AI wrote.
- "Does this do what the ticket says?"

## When NOT to use

- Naming, comments and readability: `code-readability-review`.
- Formatting and lint: `lint-checker`. Module design: `software-design-guardrails`.
- Leaked secrets and dependency risk only: `secrets-dependency-audit`.

## Procedure

1. **Fix the scope.** Find the base branch and read the whole change: `git diff <base>...HEAD`, plus uncommitted work if it is part of it. Say what you are reviewing.
2. **Learn what was asked** from the spec, ticket or PR text. No statement of intent? Ask, or write down what you infer and mark it as inferred.
3. **Pass one: is it the right thing?** For each requirement, point to the code and the test that prove it. Report what is missing, half done, or added without being asked.
4. **Pass two: does it work?** Read each changed function *with its callers*. A diff hides what it broke elsewhere. Look for:
   - inputs: empty, huge, repeated, malformed, hostile
   - failure: the call that times out, the error that is swallowed, the half-finished write
   - order: two at once, retry, cancel, restart in the middle
   - state: old data, old clients, migration and rollback
   - access: who can reach this, and whose data they get back
   - AI habits: functions or options that do not exist, a check that is always true, a fallback that hides an error, tests that assert what the code does instead of what it should do
5. **Pass three: do the tests mean anything?** For the riskiest test, ask what code change would make it fail. If you may edit locally, break the code on purpose, see the test fail, and put it back.
6. **Try to disprove each finding.** Trace it or run it. Keep it only if you can write: *with this input or state, this happens, instead of that*. Drop the rest, or list it under "not verified".
7. **Report**, worst first.

**Finished when:** every requirement has a verdict and every finding has a failing case.

## Report format

```markdown
**Verdict:** ready | ready after fixes | not ready
**Reviewed:** main...feature-x, 12 files, against docs/specs/limit/spec.md

| Requirement | Verdict | Evidence |
|---|---|---|
| REQ-001 | met | limit.py:40, test_limit.py:12 |

### Must fix
1. `limit.py:52` Two transfers at the same moment both pass the check, so the limit is exceeded. Fix: lock the row, or check inside the transaction.

### Should fix
### Not verified
```

- Give the location, the case, and one suggested fix. No praise padding, no restating the diff.
- **"No defects found" is a good result.** Say what you checked. Never invent findings to look thorough.
- Review only. Change code or post comments only when the user asks.

For a regulated or safety-related change, add the checks from `domain-profiles`.
