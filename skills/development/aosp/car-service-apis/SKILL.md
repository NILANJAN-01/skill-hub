---
name: car-service-apis
description: "Use the Android Automotive car services (android.car) correctly: CarPropertyManager, CarAudioManager, CarPowerManager, CarUserManager, CarOccupantZoneManager, CarActivityManager, CarWatchdogManager, cluster, media and remote access. Tables from the AOSP source show for each manager the service name, who may call it, permissions and Android version. Use when writing or debugging CarService clients, system apps for a head unit, audio zones, occupant zones, power policy or garage mode."
license: MIT
compatibility: Tables generated from the source of Android 10 to 17 (December 2026). A car maker can change or leave out services. Not tried on a car.
metadata:
  title: "Car service APIs (android.car)"
  category: aosp-tools
---

# Car service APIs

**The failure this prevents:** choosing a car manager that this app may not call, that this Android version does not have, or that this car leaves out.

## When to use

- An app or service that talks to CarService, or a question about which car manager does something.

## When NOT to use

- A car app for Google Play (categories, manifests, templates): `aaos-app-development`.
- A new vehicle property, the VHAL, or changes in CarService: `aosp-platform`.
- Android framework APIs, or the exact signature for one version: `android-platform-apis`.

## Procedure

1. **Settle three facts:** the Android version of the car, the kind of app (from an app store, preinstalled and privileged, platform), and whether a car maker's source or documentation is there. It beats this skill.
2. **Choose the manager** from [references/managers.md](references/managers.md). Look at "who" and "since" before you write code.
3. **Verify the methods for that version.** With `android-platform-apis` installed, run its script:
   ```bash
   python <android-platform-apis folder>/scripts/aosp_api.py find CarAudioManager --android 14
   ```
   Otherwise read `car-lib/api/current.txt` (any app) and `system-current.txt` (system apps) in the branch of that version: `https://android.googlesource.com/platform/packages/services/Car/+/refs/heads/android14-release/car-lib/api/`.
4. **Write the client** with the connection pattern below, and handle: service missing, service restarted, value unavailable, permission refused.
5. **Check on the emulator** what the service really holds: `adb shell dumpsys car_service --list`, then `adb shell dumpsys car_service --services <ServiceClass>`.

## Connect

```kotlin
private val car: Car? = Car.createCar(context, /* handler = */ null, Car.CAR_WAIT_TIMEOUT_DO_NOT_WAIT) { car, ready ->
    if (ready) {
        zones = car.getCarManager(Car.CAR_OCCUPANT_ZONE_SERVICE) as? CarOccupantZoneManager
    } else {
        zones = null          // CarService stopped: drop every manager
    }
}

// when done:
car?.disconnect()
```

- The callback runs on the main thread, again after each restart of CarService. Get the managers and register the listeners again each time.
- `Car.createCar(context)` waits up to 5 seconds. Do not call it on the main thread, and expect `null`.
- Without this callback, a crash of CarService closes your activity, or kills your process when the context is not an activity.
- `getCarManager` returns `null` for an optional service that this car lacks. Ask with `car.isFeatureEnabled(...)` (Android 11 and later).
- The class is in the `android.car` library: `useLibrary("android.car")` in Gradle, `libs: ["android.car"]` in `Android.bp`. System APIs need the system version of the library.

## Rules

- Prefer the public way. `CarHvacManager`, `CarSensorManager`, `CarCabinManager` and `CarVendorExtensionManager` are deprecated: use `CarPropertyManager`.
- For what may be shown while driving, use `CarUxRestrictionsManager`, not `CarDrivingStateManager` and not the speed.
- "Current user" is not user 0. CarService itself runs as the system user.
- Power listeners must finish in time: with a completion callback, always complete it, or the car waits before it sleeps.
- Audio volume belongs to groups and zones, not to streams. `AudioManager.setStreamVolume` is the wrong tool in a car.
- Too much writing to storage is counted: the car watchdog can stop your app. Listen with `addResourceOveruseListener`.

## Troubleshooting

| Symptom | Look at |
|---|---|
| `getCarManager` returns null | optional service, older Android, or CarService not ready |
| `SecurityException` naming `android.car.permission...` | the permission's level in the table; a privileged one also needs the allowlist |
| `NoSuchMethodError` on some cars only | the method is newer than that car: see "Differences between versions" |
| Property calls throw since a new `targetSdk` | failures became exceptions: catch `PropertyNotAvailableException` and `CarInternalErrorException` |
| Works on the emulator, not in the car | the maker's VHAL or configuration lacks it: compare `dumpsys car_service` |
| Everything stops after some hours | CarService restarted, and the listeners were not registered again |

## Safety rules for the agent

- Try calls that move, lock, heat or power something only on an emulator or bench, never in a real car without explicit approval.
- Do not add a privileged permission, an allowlist entry or an SELinux rule to make a call work. Say what is missing; the platform owner decides.
- A signal needed for safe driving does not belong in an app on the infotainment system.
- Vehicle speed, location, occupants and identity are personal data. Do not log them.
- Keep a car maker's code and signals out of outside services.
