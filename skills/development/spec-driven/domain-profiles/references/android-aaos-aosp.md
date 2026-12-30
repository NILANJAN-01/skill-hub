# Android Automotive (AAOS) and AOSP

For build, HAL and SELinux steps, use the `aosp-platform` skill. This page is about what to specify, test and prove.

## Rules that often apply (confirm with the project)

- Android Compatibility Definition Document (CDD), including its automotive section, and the compatibility test suites (CTS, VTS and others the partner agreement names)
- Driver distraction guidelines and the platform's car UX restrictions
- Google Play policies for cars, if the app is distributed there
- The vehicle maker's own HMI and safety rules, plus [automotive.md](automotive.md) when vehicle functions are controlled

## Settle first

- Layer: app, system app, car service, HAL, or kernel? This decides language, signing, permissions and the test suite.
- Android version, and is the change in system, vendor or product code?
- Is there a public API for it, or a system API or vendor property? Prefer the first that works.
- Which displays, zones and users: driver, passenger, rear seats, cluster?
- Emulator, bench or vehicle: where can each requirement be proven?

## Requirements people forget

- Behaviour while parked, idling and moving, and **at the moment the state changes** with the screen open
- User switching, guest user, and data kept per user or per vehicle
- Startup: what must be visible or audible soon after ignition
- Audio focus against navigation, calls and safety sounds
- Vehicle property unavailable, in error, or unsupported on this car
- Sleep and resume with work in progress; long periods without a network
- Day and night themes, different screen sizes and shapes, rotary controller, long translations, right-to-left text

## Failure cases to test

Car service restarts, property returns "not available", permission denied, process killed while in the background, app started directly in the restricted state, clock jump after a long sleep, storage full.

## Evidence reviewers ask for

- Module tests (`atest` or Gradle) with the build fingerprint they ran on
- Results of the compatibility modules that touch the change
- No new SELinux denials: a clean log around the test, on an enforcing build
- Screenshots or video in the driving and the parked state
- Memory, startup time and frame timing on the target hardware when the change could affect them

Helpful skills: `android-failure-triage`, `android-logcat-analyzer`, `uiautomator-test-authoring`, `adb-debug`.

## Not by an agent alone

Marking an activity as distraction optimised, adding a privileged permission, loosening SELinux policy, changing a frozen interface, writing vehicle properties on a real car, flashing a shared device.
