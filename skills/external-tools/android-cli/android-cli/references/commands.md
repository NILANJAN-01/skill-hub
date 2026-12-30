# Android CLI commands

From the [official reference](https://developer.android.com/tools/agents/android-cli/commands), December 2026. Run `android <command> -h` for your version. Add `.md` to any developer.android.com address to get it as Markdown.

For every command: `--sdk=<path>`, `-v` (more output, up to `-vvv`), `-h`. Defaults go in `~/.androidrc`, one flag per line (Windows: `%USERPROFILE%\.androidrc`).

## Project and build

| Command | Notes |
|---|---|
| `android create --list` | Templates |
| `android create --name="My App" --application-id=com.example.app --output=./my-app [template]` | Without a template: an empty Compose activity. `--min-sdk` sets the lowest version |
| `android describe [--project_dir=DIR]` | Modules, variants and where the APKs end up, as JSON files |
| `android build [reference] [-- gradle args]` | `:app@release` or a task such as `:app:bundleRelease` |
| `android install :app@release` | Builds and installs, does not start it. Or `--apks=base.apk,config.apk` |
| `android run :app` | Builds, installs and starts it. `--activity=.ui.MainActivity`, `--debug`, `--type=ACTIVITY\|WATCH_FACE\|TILE\|...` |
| `android analyze app.apk` | Permissions, version, size and R8 results of an APK, AAB, AAR or JAR. `--analysis=permissions -f json` for scripts |

A build reference is `[system://][path]?[target]`. The `?` is needed when there is a path: `android run ../my-app?:app@debug -- --offline`.

## Devices

| Command | Notes |
|---|---|
| `android emulator create [profile]` | `--list-profiles` lists them; the default is `medium_phone` |
| `android emulator start NAME` | `--headless`, `--cold` |
| `android emulator list --long`, `stop [NAME]`, `remove NAME` | `remove` deletes its data |
| `android device hub` | Mirrors a device in a window |
| `android device remote` | Reserves real devices in Google's data centres |

The documentation shows phone, tablet and desktop profiles. If `--list-profiles` shows no car, create the car device in Android Studio or with `avdmanager`; after that `android emulator start` may be tried with its name.

## Screen

| Command | Notes |
|---|---|
| `android layout` | JSON tree. `--pretty`, `--flat`, `--full` (also hidden elements), `--no-idle`, `--output=FILE` |
| `android screen capture` | `--output=FILE`, `--display-id=N`, `--annotate` draws numbers on elements |
| `android screen resolve --screenshot=ui.png --string="input tap #5"` | Turns a number from an annotated picture into coordinates, for `adb shell` |
| `android input tap\|text\|scroll\|swipe\|key` | Finds elements by selector |

Selectors: `text`, `id`, `class`, `desc` (part of the value, any case), `clickable`, `scrollable`, `enabled`, `checked`, `focused`, `selected`. Join with commas. `text=/^Submit$/` is a regular expression. Quote the whole selector.

## Compose previews, docs, SDK

| Command | Notes |
|---|---|
| `android preview list`, `render`, `release` | Draws `@Preview` functions to PNG without a device. See `android preview render -h` |
| `android docs search "question"`, then `android docs fetch kb://...` | Current official documentation: use it instead of memory |
| `android sdk list --all "platforms/*"` | `--beta`, `--canary` for other channels |
| `android sdk install platforms/android-36 emulator` | Names use `/`; the old `;` works too |
| `android skills find WORD`, `add NAME --agent=... --project=...` | Google's own skills. A changed copy is overwritten on update |

## After release

| Command | Notes |
|---|---|
| `android signals crashes list --firebase-app=ID` | Crashlytics issues; needs `android auth login`. Then `describe`, `facets`, `samples` |
| `android profiler systemtrace`, `heapdump`, `leakcanary` | Traces and memory; see `-h` for the Android version each needs |
