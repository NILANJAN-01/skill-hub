---
name: android-cli
description: "Use Google's Android CLI (the `android` command) to work without Android Studio: create a project, install SDK packages, create and start emulators, build, install and run an app, read the screen layout, tap and type, take screenshots, render Compose previews, search Android docs and inspect an APK. Use when the user mentions android-cli, `android run`, `android emulator`, `android layout`, or wants an agent to build and try an app."
license: MIT
compatibility: Needs the Android CLI installed, and a JDK for Gradle builds. Commands come from developer.android.com (December 2026) and were not run by the author; the tool changes often, so check with -h.
metadata:
  title: "Android CLI: build, run and drive apps from the terminal"
  category: android-app-tools
---

# Android CLI

`android` is Google's command line tool for people and AI agents. It is not `adb`, not `sdkmanager`, and not the old, removed `android` SDK tool.

## When to use

- Create, build, run and look at an Android app from a terminal, with proof that it works on a device.

## When NOT to use

- Gradle errors, versions or dependencies: `gradle-android`. Logs and `dumpsys`: `adb-debug`. Any raw adb command: `adb-tool`.
- Writing tests that stay in the project: `android-app-testing`.

## Procedure

1. **Check what is there.** `android -V`, then `android info`. If the first fails, the tool is missing: show the user the official [install page](https://developer.android.com/tools/agents/android-cli/download) and let them choose. On Windows: `winget install --id Google.AndroidCLI`.
2. **Never guess a flag.** `android <command> -h` is the truth for the installed version.
3. **Get a device.**
   ```bash
   android emulator list --long
   android emulator create --list-profiles
   android emulator create medium_phone
   android emulator start --headless medium_phone    # returns when the device is ready
   ```
4. **Build and run.** The target is a Gradle module and variant, not a Gradle task:
   ```bash
   android run :app                    # debug variant
   android run :app@freeDebug --device=emulator-5554
   android build :app:testDebugUnitTest      # `build` does accept a Gradle task
   ```
   `android build :app` reads `:app` as a task name. Write `android build :app@debug`.
5. **Look, act, look again.** Read the layout first; it is text and costs far less than a picture.
   ```bash
   android layout --pretty
   android input tap 'text=Sign in'
   android input text 'user@example.com' 'id=email' --submit
   android input scroll 'id=list' --dir=down --until='text=Settings'
   android layout --flat
   ```
   Take a picture for looks, or when the layout is empty (games, maps): `android screen capture --output=ui.png`.
6. **Report proof:** the command, the variant, the device and API level, and what the layout showed after the action. "It built" is not "it works".

All commands with their flags: [references/commands.md](references/commands.md).

## Several devices, several screens

- With more than one device, pass `--device=<serial>` from `adb devices` every time.
- `android input` acts on the default display only. For a car or a foldable, capture with `--display-id=<id>` and send input with `adb shell input -d <id> ...`.

## Troubleshooting

| Problem | Do this |
|---|---|
| A selector matches several elements | Add properties: `'id=save,clickable=true'`. Use `--match=first` only when any will do |
| "still changing" on an animated screen | Wait for the end state; `--idle-interval=0` acts at once |
| Wrong SDK used | `android info sdk`, then `--sdk=<path>` or a line in `~/.androidrc` |
| Emulator starts in a strange state | `android emulator start --cold <name>` |
| Changes do not show after install | `--use-delta-install=false` |

## Safety rules for the agent

- Ask before you install the CLI, install SDK packages (large, with licences), or run `emulator remove`, `sdk remove` or `sdk update --force`.
- Before you act on a real phone, say which one. Taps can send, buy or delete.
- `android init` and `android skills add` write files into the folders of every AI tool found. Ask first, and prefer `--agent` and `--project`.
- The tool sends usage data to Google. `--no-metrics` turns that off for a command; offer it for confidential work.
- Never put passwords in `android input text`: they stay in the shell history.
