# Workflow patterns

Replace `<sha>` with the commit of the version in the comment, looked up at that moment. Check the current versions too: https://github.com/actions.

## Test every pull request

```yaml
name: CI
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@<sha> # v7
      - uses: actions/setup-node@<sha> # v7
        with:
          node-version-file: .nvmrc
          cache: npm
      - run: npm ci
      - run: npm test
```

## Use untrusted text safely

```yaml
      - name: Check the title
        env:
          TITLE: ${{ github.event.pull_request.title }}
        run: |
          if ! printf '%s' "$TITLE" | grep -Eq '^[A-Z]+-[0-9]+'; then
            echo "Start the title with a ticket number"; exit 1
          fi
```

Untrusted: titles, bodies, comments, branch names (`head_ref`), commit messages, author names.

## Matrix

```yaml
    strategy:
      fail-fast: false        # see every failure, not only the first
      matrix:
        os: [ubuntu-latest, windows-latest]
        python: ["3.9", "3.13"]
```

Quote version numbers: `3.10` without quotes is the number 3.1.

## Deploy after approval

```yaml
  deploy:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    timeout-minutes: 20
    environment: production     # required reviewers are set in the repository settings
    concurrency:
      group: production
      cancel-in-progress: false # never stop a deployment halfway
    permissions:
      contents: read
      id-token: write           # short-lived cloud login (OIDC) instead of a stored key
```

## Keep test reports when a run fails

```yaml
      - uses: actions/upload-artifact@<sha> # v7
        if: ${{ !cancelled() }}
        with:
          name: reports-${{ matrix.os }}
          path: reports/
          retention-days: 7
```

## Keep pinned actions up to date

`.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

Sources: [secure use](https://docs.github.com/en/actions/reference/security/secure-use), [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).
