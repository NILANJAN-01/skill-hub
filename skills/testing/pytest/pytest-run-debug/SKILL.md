---
name: pytest-run-debug
description: "Run pytest and explain failures from JUnit XML: missing fixtures, import and collection errors, assertion and setup failures, rerun commands, flaky tests and CI setup. Use when pytest fails locally or in CI."
license: MIT
compatibility: Checked with pytest 9.2. The report script needs Python 3.8+ (standard library only).
metadata:
  title: "Pytest run and debug"
  category: pytest-tools
---

# Pytest run and debug

`scripts/` and `references/` are inside this skill's folder.

## When to use

- pytest fails locally or in CI and the cause has to be found.
- Tests are flaky, slow or behave differently in CI.
- pytest has to run in CI with reports and coverage.

## When NOT to use

- Writing or reorganising tests: `pytest-test-authoring`.
- Generic JUnit XML from Java builds: `junit-run-reports`.

## Procedure

1. **Run with a report:**
   ```bash
   python -m pytest --junitxml=report.xml -o junit_family=xunit1
   ```
2. **Explain it:**
   ```bash
   python scripts/pytest_results.py report.xml
   ```
   Work from the top: collection errors first (their tests never ran), then fixtures, then assertions.
3. **Reproduce one:** the printed rerun command, or `python -m pytest "tests/test_x.py::test_y" -vv -x`. Useful: `--lf` (last failed), `-l` (show locals), `--pdb`, `--durations=10`, `--setup-show`.
4. **Decide:** code bug, test bug or environment. Say which, with the evidence.
5. **Fix, rerun** the failed tests, then the whole suite.

**Flaky?** Collect several reports and pass them all. Then look for shared state, order (`-p no:randomly` or random order plugins), time, network and parallel runs (`-n`).

**CI setup, coverage and parallel runs:** [references/ci.md](references/ci.md).

## Safety rules for the agent

- Running tests executes project code and may touch databases or services: confirm the target first.
- Reports and logs can contain secrets and personal data: do not send them outside.
- Do not make a run green with `skip`, `xfail`, retries or `|| true` without the user's agreement.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError` in collection | Use `python -m pytest`, set `pythonpath`, or install the package |
| `'x' not found in markers configuration` | Register the marker |
| Exit code 5 | No tests collected: check paths, names and `-k` |
| Passes alone, fails together | Shared state; look at module and session fixtures |
