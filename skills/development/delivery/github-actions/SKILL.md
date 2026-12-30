---
name: github-actions
description: "Write, secure, speed up and debug GitHub Actions workflows, with a script that audits them for script injection, unpinned actions, wide token permissions and missing timeouts. Use when adding CI/CD on GitHub, editing .github/workflows, or when a workflow run fails, hangs or is slow."
license: MIT
compatibility: The audit script needs Python 3.8+ (standard library only). Reading run logs needs the gh command, signed in.
metadata:
  title: "GitHub Actions workflows"
  category: delivery-tools
---

# GitHub Actions workflows

`scripts/` and `references/` are inside this skill's folder.

## When to use

- Adding CI or a deployment on GitHub, or reviewing `.github/workflows/*.yml`.
- A run failed, hangs, never starts or takes too long.

## When NOT to use

- GitLab: the `gitlab-ci-*` skills.
- The workflow is fine and a test fails: the skill for that test tool, or `bug-diagnosis`.

## Write or change a workflow

1. Read the existing workflows and find the commands the project really uses (package scripts, build files, README). Run them locally first; CI must run the same ones.
2. Start from [references/patterns.md](references/patterns.md). Every workflow has:
   - `permissions: contents: read` at the top, and more only on the job that needs it;
   - `timeout-minutes` on every job;
   - `concurrency` that cancels old runs of a pull request, but never a deployment.
3. Pin third-party actions to a full commit SHA with the version in a comment. A tag can be moved to other code. Look the SHA up (`git ls-remote https://github.com/<owner>/<repo> <tag>^{} <tag>`); never write one from memory.
4. Audit, and fix every `error`:
   ```bash
   python scripts/gha_audit.py .
   ```
5. Push to a branch and watch it: `gh run watch`. A workflow is proven only by a run. If you cannot run it, say so.

## Security rules

- **Never put `${{ github.event... }}` text inside `run:` or `script:`.** A pull request title can then run commands. Pass it through `env:` and use `"$TITLE"`.
- **Do not check out pull request code under `pull_request_target` or `workflow_run`.** Those runs have secrets. Recent versions of `actions/checkout` guard against this; do not switch that protection off.
- Prefer short-lived cloud logins (OIDC, `id-token: write`) to stored keys. Put production secrets in an environment with required reviewers.

## Debug a run

1. `gh run view <id> --log-failed`. Read the **first** error, not the last.
2. Match it to the table, then change one thing.
3. Does the same command fail locally? Then it is the code. If only CI fails, compare versions, operating system, environment variables, file-name case and time zone.
4. For more detail, re-run with debug logging: `gh run rerun <id> --debug`.

| Symptom | Likely cause |
|---|---|
| Workflow never starts | Wrong `on:` branch or path filter, invalid YAML, or a schedule in a file that is not on the default branch |
| `Resource not accessible by integration` | The job's `permissions:` lack a scope; pull requests from forks get a read-only token |
| Secret is empty | Forks get no secrets; or it belongs to an environment the job does not name |
| Push made by a workflow starts nothing | Events made with `GITHUB_TOKEN` do not start new workflows (except manual and repository dispatch) |
| Pipe hides a failing command | Set `shell: bash`, which adds `pipefail` |
| Job waits and is then cancelled | No free runner. Check the label and GitHub's status page before changing code |
| Cache never hits | The key changes every run, or the cache belongs to another branch |

## Make it faster

Measure first: which job and step take the time? Then, in order: cancel outdated runs, cache dependencies with the setup action's own `cache:` option, run independent jobs in parallel, split slow tests with a matrix, skip work with path filters. A required check that is skipped by a path filter stays pending, so filter inside the job for those.

## Safety rules for the agent

- Ask before adding a third-party action, changing permissions or secrets, or triggering a deployment.
- Never print a secret, not even encoded.
- Do not make a red run green by deleting the check, `continue-on-error` or `|| true`.
