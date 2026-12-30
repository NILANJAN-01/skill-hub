---
name: android-app-testing
description: "Test Android apps: choose between local, Robolectric, Compose UI, Espresso and device tests, then write them for ViewModels, Flow, Room, Hilt and Compose screens, with fakes, runTest, screenshot tests and Gradle managed devices in CI. Use when adding tests to an Android app, testing a Compose screen or ViewModel, setting up androidTest, or fixing slow or flaky Android tests."
license: MIT
compatibility: Needs the project's Gradle wrapper and a JDK; device tests need an emulator or device. Checked against developer.android.com in December 2026.
metadata:
  title: "Android app testing"
  category: android-app-tools
---

# Android app testing

**The failure this prevents:** slow device tests for logic that a one-second test covers, and passing tests that check mocks instead of behaviour.

## When to use

- Adding tests to an app, testing a screen or ViewModel, or repairing slow or flaky tests.

## When NOT to use

- Several apps, system screens or the notification shade: `uiautomator-test-authoring`.
- Plain Kotlin classes and coverage reports: `kotlin-unit-test`. A red CI run: `android-failure-triage`.
- Car apps while driving: `aaos-app-testing`.

## Procedure

1. **See what exists:** test libraries in the version catalog, one good test nearby, the custom runner, the CI job. Follow them.
2. **Pick the cheapest test that can fail for the right reason:**

   | To prove | Use | Folder |
   |---|---|---|
   | Rules, mapping, a ViewModel's states | JUnit with fakes and `runTest` | `src/test` |
   | A Compose screen shows a state and sends events | Compose test on Robolectric | `src/test` |
   | How it looks: themes, font sizes, widths | screenshot test, with the tool the project uses | as that tool needs |
   | Room queries and migrations | in-memory database, `MigrationTestHelper` | `src/androidTest` |
   | A few complete journeys, WebView, camera, real permissions | device test | `src/androidTest` |

3. **List the cases first:** each UI state, each user action, failure, empty, slow, rotation. Then write. Code to copy: [references/recipes.md](references/recipes.md).
4. **Watch each test fail once.** Break the code, see it red, put it back. A test that never failed proves nothing.
5. **Run narrow, then wide:**
   ```bash
   ./gradlew :app:testDebugUnitTest --tests "com.example.orders.*"
   ./gradlew :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.example.OrdersTest
   ```
   On Windows: `gradlew.bat`. Look in the report that tests really ran: a wrong filter or an up-to-date task can run none.

**Finished when:** each case from step 3 has a test or a stated reason, each test was seen failing, and three runs in a row pass.

## Rules

- Fakes you write yourself before mocks. Mock only at a border you do not own.
- Find elements as a user does: text or content description. Use `testTag` when there is no other way.
- Never `Thread.sleep`. Compose tests wait by themselves; for other work use `waitUntil`, an idling resource or virtual time.
- Inject dispatchers and clocks. All test dispatchers in a test share one scheduler.
- Robolectric is not a device: it cannot prove rendering, performance, or what a manufacturer changed.
- Each test makes its own data and works alone, in any order.

## Flaky or slow

| Symptom | Usual cause |
|---|---|
| Passes alone, fails in the suite | shared state: singletons, database, `Dispatchers.setMain` not reset |
| "Module with the Main dispatcher had failed to initialize" | no `MainDispatcherRule` in a local test |
| The ViewModel state stays at its first value | nobody collects a `WhileSubscribed` flow in the test |
| The Compose test never becomes idle | an endless animation: stop the clock with `mainClock.autoAdvance = false` |
| Fails only in CI | animations on, small screen, other language, slow emulator: use a managed device |
| `No tests found` | wrong runner, or JUnit 5 tests without its platform |

## Safety rules for the agent

- Device tests can clear app data. Ask before running them on a personal phone.
- Do not delete, ignore or loosen a failing test to get green. Find out whether the test or the app is wrong.
- Do not update screenshot references until a person has looked at the difference.
- Never test against production servers or real accounts.
