# Cypress in CI

## GitHub Actions (template: adapt the start command and port, then run it once)

```yaml
name: e2e
on: [pull_request]
permissions:
  contents: read
jobs:
  cypress:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 24
          cache: npm
      - run: npm ci
      - run: npx cypress verify
      - name: Start the app and run the tests
        env:
          CYPRESS_adminPassword: ${{ secrets.E2E_ADMIN_PASSWORD }}
        run: |
          npm start &
          npx wait-on http://localhost:3000
          npx cypress run --browser chrome \
            --reporter junit --reporter-options "mochaFile=results/junit-[hash].xml"
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: cypress-results
          path: |
            results/
            cypress/screenshots/
```

Add `wait-on` as a dev dependency so `npx` does not download it during the run.

## Other CI systems

The same four steps: install with `npm ci`, start the app and wait for it, run `npx cypress run` with the JUnit
reporter, keep `results/` and screenshots even when the run fails.

## Speed

Split specs across jobs with `--spec` lists. Cache npm and the Cypress binary cache folder.
