---
name: android-app-development
description: "Write and review Android app code in Kotlin: Jetpack Compose screens, ViewModel and UI state, repositories, coroutines and Flow, lifecycle, permissions, background work, manifest and exported components. A script finds common mistakes. Use when building or changing an Android screen or feature, fixing state lost on rotation, leaks or recomposition, or reviewing Android code."
license: MIT
compatibility: The audit script needs Python 3.8+ (standard library only). Checked against developer.android.com in December 2026.
metadata:
  title: "Android app development"
  category: android-app-tools
---

# Android app development

**The failure this prevents:** code that works in a quick try and breaks on rotation, in the background, on a slow network or on a newer Android version.

## When to use

- A new screen or feature, a change to app code, or a review of it.

## When NOT to use

- Build errors and versions: `gradle-android`. A crash log: `android-logcat-analyzer`. Tests: `android-app-testing`.
- Car apps: `aaos-app-development`. Platform code: `aosp-platform`.

## Procedure

1. **Read before writing.** Find `minSdk`, `targetSdk`, the version catalog, and the nearest similar screen. Follow the project: Views or Compose, Hilt or not, its names and modules. Do not bring in a new library or pattern unasked.
2. **Check APIs, not memory.** Jetpack changes fast. Look up each API that is new to the project, at the version the project uses.
3. **Design the state first.** Write down the screen's states (loading, content, empty, error), the user's actions, and where each value lives:

   | Value | Lives in | Survives |
   |---|---|---|
   | Data of the app | repository (database, network) | everything |
   | Screen state | `ViewModel` as `StateFlow` | rotation |
   | What the user typed, an open id | `SavedStateHandle`, `rememberSaveable` | rotation and process death |
   | Animation, scroll, an open menu | `remember` in the composable | recomposition |

4. **Build from the data up:** repository, `ViewModel`, screen. Code to copy: [references/patterns.md](references/patterns.md).
5. **Run the audit** on the module you changed:
   ```bash
   python scripts/android_audit.py path/to/app
   ```
   `scripts/` is inside this skill's folder. A finding is a hint: read the code before you change it. Fix what you added; report older findings and leave them.
6. **Prove it.** Build it, run the tests and the project's lint, then try the screen: rotate, go to the background and back, turn the network off, use a large font and dark theme. For process death: background the app, then `adb shell am kill <package>`, and open it from recent apps.

**Finished when:** each state was seen on a device or in a preview, the checks in step 6 pass, and you say which ones you did not run.

## Rules that prevent most bugs

- The UI reads state and sends events. It never calls a data source.
- One immutable `uiState` per screen, collected with `collectAsStateWithLifecycle()`.
- No `Context`, `View` or `Activity` in a `ViewModel`.
- One-time results ("saved") are state that the UI clears after showing, not an event stream that can be missed.
- Suspend functions are safe to call from the main thread: the one that does the slow work switches the dispatcher, and the dispatcher is injected.
- When you catch `Exception` around suspend calls, throw `CancellationException` again.
- Stable `key` in lazy lists; no slow work and no state writes during composition.
- Text in resources; colours and sizes from the theme; touch targets of at least 48 dp; a `contentDescription` for icons that do something.
- Work that must finish goes to `WorkManager`. A foreground service is only for work the user notices, and needs a type and its permission.
- Ask for a permission when the user starts the feature, and make "no" work.
- `exported="true"` only for components that others must open. Check everything that arrives in an `Intent` or deep link.

## Safety rules for the agent

- Do not raise `minSdk`, `targetSdk` or library versions as a side effect. Each is its own change.
- A database change needs a Room migration and a test. Never add `fallbackToDestructiveMigration` to get past an error: it deletes user data.
- No keys, passwords or signing files in code or resources: anything in an APK can be read.
- Do not silence lint, R8 or a crash with a blanket rule or an empty `catch`.
