---
name: aaos-app-development
description: "Build apps for Android Automotive OS (AAOS) cars: choose the category (media, navigation, POI, video, games), set up the automotive module and manifest, CarAppService, Car App Library templates, UX restrictions, CarPropertyManager and vehicle data. A script audits the manifest. Use when making a car or infotainment app, porting a phone app to AAOS, reading vehicle speed or gear, or fixing an app rejected for cars."
license: MIT
compatibility: The audit script needs Python 3.8+ (standard library only). Checked against developer.android.com and AOSP in December 2026; not tried on a car.
metadata:
  title: "Android Automotive OS app development"
  category: android-app-tools
---

# Android Automotive OS app development

**The failure this prevents:** building a normal screen for use while driving. The car blocks it, Google rejects it, and it can distract a driver.

## When to use

- A new car app, a phone app that should run in cars, vehicle data in an app, or a rejected review.

## When NOT to use

- Which `android.car` manager a system app needs: `car-service-apis`. Vehicle HAL, SELinux, changes to CarService: `aosp-platform`.
- Testing while driving: `aaos-app-testing`. General app code: `android-app-development`.

## First: which car, which kind of app

**Android Auto** runs on the phone and shows on the car's screen. **Android Automotive OS** runs in the car itself. They share code but need different manifests and modules. Ask which one is meant.

| The app is | How its screen is made | While driving |
|---|---|---|
| Media (audio) | You supply a media browser service; the car draws the screen | works |
| Navigation, points of interest, smart home, weather | Car App Library templates; the car draws them | works, within template limits |
| Video, games, browsers | Your own activities | blocked; audio stops |
| Messaging and calls | Android Auto only | not an AAOS app |
| Built by the car maker, preinstalled | Own activities, possible with system permissions | only if designed and approved for it |

Anything else is not allowed on Google Play for cars. Say this before writing code.

## Procedure

1. **Settle the category and the channel** (Google Play, a car maker's store, preinstalled). They decide the manifest, the permissions and the tests.
2. **Split the modules:** shared logic, `:app` for the phone, `:automotive` for the car. Media and templated apps need their own car build. Video, games and browsers can use one build for both.
3. **Write the manifest** from [references/manifests.md](references/manifests.md), then check it:
   ```bash
   python scripts/aaos_audit.py path/to/project
   python scripts/aaos_audit.py path/to/merged/AndroidManifest.xml --category media
   ```
   `scripts/` is inside this skill's folder. Check the merged manifest too: libraries can add a launcher activity.
4. **Build the screens** the category allows. For templates: at most five steps for a task, and the fifth must be one of a few allowed types. Plan the steps before coding.
5. **Handle vehicle data and driving** as in [references/vehicle-data.md](references/vehicle-data.md).
6. **Test on the car emulator**, parked and driving: `aaos-app-testing`.

**Finished when:** the audit has no errors, the parked and the driving behaviour were both seen on an emulator, and the items of the [car app quality list](https://developer.android.com/docs/quality-guidelines/car-app-quality) for your category are ticked or explained.

## Rules

- React to `CarUxRestrictionsManager`. Never work out "is driving" from speed or gear: the rules differ by country and by screen.
- Expect any vehicle value to be missing. Each has a status: show "not available", never 0.
- With the Car App Library, use its `CarHardwareManager`: the same code works on Android Auto.
- Do not assume a phone: no camera, no telephony, a fixed screen direction, system bars on any side, perhaps no back button, only some Google Play services.
- A car has several users and sleeps instead of restarting. Keep data per user, and refresh after waking up.
- Networks come and go on the road. Load early, cache, and show old data as old.

## Safety rules for the agent

- **Never add `distractionOptimized` to make a blocked screen appear.** The system trusts this mark without checking. It needs a person who answers for driver safety.
- Never write vehicle properties (doors, windows, climate) on a real car without explicit approval for that car.
- `ALLOW_ALL_HOSTS_VALIDATOR` is for debug builds only.
- Speed, location and vehicle identity are personal data: ask only for what the feature needs, and do not log them.
- A car maker's documents and signals may be confidential. Do not paste them into outside services.
