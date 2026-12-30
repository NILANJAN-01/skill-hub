---
name: aaos-app-testing
description: "Test apps on Android Automotive OS (AAOS): set up the car emulator, simulate driving and parking, check UX restrictions and driver distraction, inject vehicle properties (speed, gear), test Car App Library screens, displays, rotary input, user switching and sleep. Use when testing a car or infotainment app, faking vehicle speed or gear on an emulator, writing AAOS test cases, or preparing a car app for Play review."
license: MIT
compatibility: Needs adb and an Android Automotive emulator image without Google Play. Commands were checked in the AOSP source of Android 14 to 17, not run by the author.
metadata:
  title: "Android Automotive OS app testing"
  category: android-app-tools
---

# Android Automotive OS app testing

**The failure this prevents:** testing a car app only while parked. Most rejections and all safety problems happen at the moment the car starts to move.

## When to use

- Testing any app in a car: by hand, automated, or before a Play review.

## When NOT to use

- Building the app: `aaos-app-development`. CTS, VTS or platform tests: `aosp-platform`.
- Finding elements on the screen: `android-uiautomator-locators`. Explaining a failed run: `android-failure-triage`.

## Procedure

1. **Choose the right emulator image.** This decides whether the result means anything:

   | To test | Image |
   |---|---|
   | Driving, blocking, vehicle data | Automotive **without** Google Play |
   | Store, billing, Google account, maps | Automotive **with** Google Play |
   | A phone app offered to cars | one with compatibility mode |

   With a Google Play image, a screen marked for driving is shown only if the app came from Play. Your own build looks broken there.
2. **Check that it is a car, and note what it is:**
   ```bash
   adb shell pm has-feature android.hardware.type.automotive
   adb shell getprop ro.build.version.sdk
   adb shell am get-current-user
   adb shell cmd car_service get-do-activities com.example.app      # screens allowed while driving
   ```
3. **Test the change from parked to driving, with the screen open:**
   ```bash
   adb shell cmd car_service emulate-driving-state park
   # open the app and start what you test
   adb shell cmd car_service emulate-driving-state drive
   # look: blocked, or adapted? has the audio stopped?
   adb shell cmd media_session dispatch play                        # must not start playback again
   adb shell cmd car_service emulate-driving-state park
   ```
   Then start the app **while** driving. If a command is refused or unknown, use the emulator's extended controls: *Car sensor data*, with a speed above 0 and a gear other than P.
4. **Test vehicle data:** normal values, limits, missing, error, fast changes. Commands: [references/car-commands.md](references/car-commands.md).
5. **Work through the matrix** below for your kind of app.
6. **Automate what repeats:** template screens as fast local tests, the driving change as a device test. Code: [references/automation.md](references/automation.md).
7. **Put the car back:** park, `enable-uxr true`, day/night to `sensor`, overlays off. Then write the report: image, API level, screen size, user, build, what passed, and what still needs a real car.

**Finished when:** each line of the matrix has a result with evidence, or a reason why it does not apply.

## Test matrix

| Area | Check |
|---|---|
| Driving, video or game | Cannot be opened; an open app is covered; audio stops; a media button does not restart it |
| Driving, templates or media | Works; five steps at most; no moving text or animation |
| Speed | Opens and loads within 10 seconds; buttons react within 2 |
| Return | The app comes back as it was |
| Screens | landscape, portrait, ultrawide; system bars on the left or right; cut-outs; day and night |
| Input | touch, rotary knob (focus is visible, no trap), voice for media and navigation |
| Navigation in the app | No dead end without a system back button |
| Vehicle data | "Not available" is shown, not 0; permission refused; correct units |
| Users | Second user and guest: no data from the first; switching during playback |
| Power | After sleep: fresh data, sensible playback, no crash |
| Network | Offline start, lost connection, slow connection |

The limits come from Google's [car app quality list](https://developer.android.com/docs/quality-guidelines/car-app-quality); it also holds the rules for each category.

## Troubleshooting

| Problem | Cause |
|---|---|
| The app never shows while driving, though it is marked | Google Play image: use one without it |
| The app shows while driving, but must not | It is marked `distractionOptimized`, or `enable-uxr false` is still set |
| The install works, but the app is missing | Installed for another user: `adb install --user <id>` |
| `inject-vhal-event` works, but the app sees no change | wrong area, no permission, or the property is not in this image |
| `SecurityException` from `car_service` | A user build: these commands need a userdebug image |

## Safety rules for the agent

- **Emulator or bench only.** Never fake speed, gear, power or errors in a real car: other systems may react. Check the device with the user before the first command.
- `enable-uxr false` switches off driver protection. Use it only on an emulator, and turn it on again.
- A pass on an emulator says nothing about heat, sunlight, real networks or a car maker's changes. Say so in the report.
- Logs from a car can hold location and identity. Remove them before you share a log.
