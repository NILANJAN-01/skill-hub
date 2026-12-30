# How a framework API works inside

Paths are in `frameworks/base` unless another repository is named. They hold for most services; check with a search, since services move into modules.

## From the call to the work

```
app: context.getSystemService(PowerManager.class)
  SystemServiceRegistry          core/java/android/app/       makes the manager and finds the binder
  PowerManager                   core/java/android/os/        client: thin, in the app's process
  IPowerManager.aidl             core/java/android/os/        the binder interface
  -------- process border --------
  PowerManagerService            services/core/java/com/android/server/power/     in system_server
    checks the permission, clears the calling identity, does the work
  HAL                            hardware/interfaces/...
```

To find the code for any manager:

1. Its service name: the constant in `Context`, such as `POWER_SERVICE = "power"`.
2. `registerService(Context.X_SERVICE` in `SystemServiceRegistry.java`: the manager class and the AIDL interface.
3. The class that `extends IPowerManager.Stub`: the service. The search `extends I<Name>.Stub` finds it.
4. In that class: `enforceCallingOrSelfPermission`, `enforceCallingPermission`, `@EnforcePermission`. These are the real rules.

## On a device

```bash
adb shell service list                      # binder names on this device
adb shell dumpsys <name>                    # state of a service
adb shell cmd <name> help                   # commands, when it has any
adb shell dumpsys package com.example.app   # permissions: requested, granted
adb shell pm list permissions -f -g         # permissions on this device, with their level
```

## Which list says what

| File | Holds |
|---|---|
| `core/api/current.txt` | public API |
| `core/api/system-current.txt` | what `@SystemApi` adds |
| `core/api/module-lib-current.txt` | for modules |
| `core/api/test-current.txt` | `@TestApi` |
| `core/res/AndroidManifest.xml` | permissions and their protection level |
| `packages/services/Car/car-lib/api/` | the same lists for `android.car` |
| `packages/services/Car/service/AndroidManifest.xml` | car permissions |

Before Android 12 the framework lists were in `api/`. The script handles that.

## Changing an API

- A list file is made by the build. Change the code and its annotations, then run the update command that the failed API check prints. Never edit the list to get past the check.
- A public or system API is a promise: it can be deprecated, not removed or changed. New ones need documentation, null annotations, `@RequiresPermission`, a CTS test and an API review.
- Building, AIDL versions and SELinux: `aosp-platform`.

## Hidden APIs

`@hide` in a comment, or the `@Hide` annotation, keeps a member out of every list. Apps are also stopped at run time ([rules](https://developer.android.com/guide/app-compatibility/restrictions-non-sdk-interfaces)). Google's `veridex` tool finds such calls in an APK; `adb logcat | grep "Accessing hidden"` shows them on a device.
