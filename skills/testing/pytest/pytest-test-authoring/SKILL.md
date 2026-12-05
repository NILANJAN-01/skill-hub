---
name: pytest-test-authoring
description: "Design pytest suites: fixtures, conftest, parametrize, markers, monkeypatch, strict config, and a script that finds tests that never run or cannot fail. Use when organising or reviewing a pytest suite; for one file's tests use python-unit-test."
license: MIT
compatibility: Examples checked with pytest 9.2. The audit script needs Python 3.8+ (standard library only).
metadata:
  title: "Pytest test authoring"
  category: pytest-tools
---

# Pytest test authoring

`scripts/` and `references/` are inside this skill's folder.

## When to use

- Setting up or reorganising a pytest suite.
- Reviewing tests for quality: do they run, and can they fail?

## When NOT to use

- Writing tests for one given Python file and running them: `python-unit-test`.
- A run has failed: `pytest-run-debug`.

## Rules for tests

1. One behaviour per test, named for it: `test_negative_tax_is_rejected`.
2. **Fixtures** for setup, smallest scope that works; `yield` for cleanup; shared ones in `conftest.py`.
3. **Parametrize** instead of copying tests or looping inside one; give `ids`.
4. **Isolate:** `tmp_path` for files, `monkeypatch` for environment and attributes. No order dependence.
5. `pytest.raises(SpecificError, match=...)`; `pytest.approx` for floats.
6. No sleeps and no real network in unit tests.
7. `skip` and `xfail` always carry a reason; make `xfail` strict.

Examples and a strict configuration: [references/patterns.md](references/patterns.md).

## Procedure

1. Read the pytest configuration, `conftest.py` files and two test files; follow their style.
2. Audit:
   ```bash
   python scripts/pytest_audit.py tests
   ```
   Fix every `error` first: those tests do not run or cannot fail. Judge each `warn`. `--fail-on error` for CI.
3. Write or fix tests.
4. Run them: `python -m pytest -q`. A new test should fail when the behaviour is broken; check once.
5. Report counts, what changed and what was not run.

## Safety rules for the agent

- Running tests executes the project's code. Ask first for an unfamiliar repository.
- Ask before installing pytest or plugins, or adding configuration.
- Never weaken or delete an assertion to get a pass. If the code is wrong, say so.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Test not collected | File `test_*.py`, function `test_*`, class `Test*` without `__init__` |
| `fixture 'x' not found` | Define it in the file or a `conftest.py` above it |
| `import file mismatch` | Give test files unique names or add `__init__.py` |
| `no-assert` on a test that checks through a helper | Name the helper `assert_*` or `check_*` |
