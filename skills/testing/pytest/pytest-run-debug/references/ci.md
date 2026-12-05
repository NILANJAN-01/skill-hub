# Pytest in CI

## Coverage and parallel runs

Needs `pytest-xdist` and `pytest-cov`:

```bash
python -m pytest -n auto --cov=shop --cov-report=term --cov-fail-under=90 --junitxml=report.xml
```

## GitHub Actions (template: adapt package name and requirements, then run it once)

```yaml
name: tests
on: [pull_request]
permissions:
  contents: read
jobs:
  pytest:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
          cache: pip
      - run: pip install -r requirements-test.txt
      - run: python -m pytest -n auto --cov=shop --cov-report=term --junitxml=report.xml -o junit_family=xunit1
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: pytest-report
          path: report.xml
```

Pin versions in `requirements-test.txt`.

## Other CI systems

Install pinned requirements, run with `--junitxml`, and keep the report even when the run fails.
