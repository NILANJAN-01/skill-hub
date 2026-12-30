---
name: dependency-upgrade
description: "Upgrade libraries, frameworks and language versions safely in any ecosystem: read the real breaking changes, go one major at a time, prove it with tests and keep a way back. Use when updating dependencies, moving to a new major version, handling Dependabot or Renovate pull requests, fixing a vulnerable package or solving version conflicts."
license: MIT
compatibility: Works with any package manager. Needs permission to run the project's build and tests, and access to release notes.
metadata:
  title: "Dependency upgrades"
  category: code-quality-tools
---

# Dependency upgrades

**The failure this prevents:** twenty packages updated at once, something breaks, and nobody knows which one did it.

## When to use

- Moving to a new major version of a library, framework, runtime or build tool.
- Working through update pull requests or a security report.
- `peer dependency`, `version conflict` or `could not resolve` errors.

## When NOT to use

- A special skill exists: `playwright-upgrade`, `junit-migration`, `uiautomator-migration`, `gradle-android`.
- Finding out which packages are vulnerable: `secrets-dependency-audit` first, then this.

## Procedure

1. **Get a clean start.** Run the build and tests before you change anything, and record the result. Failures that already exist are not caused by the upgrade.
2. **List what is behind** with the package manager's own command (`npm outdated`, `pip list --outdated`, `mvn versions:display-dependency-updates`, `cargo update --dry-run`, `dotnet list package --outdated`). Sort it:

   | Group | How |
   |---|---|
   | Security fix | First and alone. Take the smallest version that fixes it |
   | Patch and minor | Together, in small related groups |
   | Major | One at a time, each its own change |
   | No longer maintained | Do not upgrade; suggest a replacement to the user |

3. **Read the changes, do not remember them.** Your knowledge of a library may be out of date. Read the release notes and migration guide of *every* version between the current and the target one. Write down only the breaking changes that touch code this project has; search for each.
4. **Check that it fits:** required language, runtime and platform versions; packages that must move together; licence changes.
5. **Go one major at a time**, even when the target is three ahead. On the last version before each major, fix the deprecation warnings first; they tell you what the next one removes.
6. **Change version and lock file with the package manager**, not by hand. Use the official codemod if there is one, and review its diff like any other code.
7. **Prove it:** build, types, linter, all tests, then start the app and use the parts that depend on the package. Compare warnings, bundle size and start time when they matter. Code with no test needs one *before* the upgrade.
8. **One commit per step**, so that `git bisect` and `git revert` work.

**Finished when:** the same checks as in step 1 pass, no new warnings are unexplained, and every breaking change on your list is marked "not used", "changed" or "tested".

## Solve a version conflict

1. Ask the tool who needs what: `npm explain <pkg>`, `pip check`, `mvn dependency:tree`, `gradlew dependencyInsight --dependency <pkg>`, `cargo tree -i <pkg>`.
2. Look for a version that satisfies everyone, usually by upgrading the package that holds the old one.
3. Only then force a version (`overrides`, `resolutions`, constraints), with a comment: why, and when it can go.

`--force` and `--legacy-peer-deps` hide the conflict. They do not solve it.

## Report

> **Upgraded:** from, to. **Breaking changes that apply:** ... **Changed:** ... **Checked:** commands and results. **Not checked:** ... **Way back:** revert commit ...

## Safety rules for the agent

- Ask before a major upgrade the user did not name, adding or replacing a package, or changing the runtime version.
- Check the exact package name and publisher before you install. A near-identical name may be malicious.
- Do not weaken or delete tests to get a green run.
- Delete a lock file only if the user agrees: it changes every version at once.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Works here, fails in CI | Different runtime version, or the lock file was not committed. Use the clean install command (`npm ci`) |
| Error deep inside a package | Two copies of it are installed: step 1 of the conflict list |
| Types break, the app runs | The type package has its own version: move both |
| Vulnerability has no fixed version | Check whether the project uses the affected part. Tell the user the options: replace, isolate or accept |
