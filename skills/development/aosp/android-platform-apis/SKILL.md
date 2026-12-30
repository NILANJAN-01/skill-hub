---
name: android-platform-apis
description: "Find the right Android platform API in Google's AOSP source and say who may call it: public, @SystemApi, module, test or hidden (@hide), its permission and protection level, and which Android version has it. A script reads the official API lists for any release, framework and android.car. Use when asking about system services, hidden or system APIs, privileged permissions, a SecurityException or NoSuchMethodError, or how a framework manager works."
license: MIT
compatibility: The script needs Python 3.8+ (standard library only) and internet access to android.googlesource.com, or a local AOSP checkout. Tried on the source of Android 10 to 17.
metadata:
  title: "Android platform APIs from the AOSP source"
  category: aosp-tools
---

# Android platform APIs from the AOSP source

**The failure this prevents:** an API from memory that does not exist in this Android version, or that this app is not allowed to call.

## When to use

- Which API does this, may my app use it, which permission, since which version, how does it work inside.

## When NOT to use

- Choosing a car manager and using it: `car-service-apis`. Changing or building the platform: `aosp-platform`.
- Normal Jetpack app code: `android-app-development`.

## Procedure

1. **Ask two things first:** which Android version (`adb shell getprop ro.build.version.release`), and what kind of app: a normal app, a preinstalled privileged app, signed with the platform key, or part of the platform. Without these there is no right answer.
2. **Look it up:**
   ```bash
   python scripts/aosp_api.py find PowerManager.reboot --android 14
   python scripts/aosp_api.py find android.os.PowerManager --android 14 --limit 80
   python scripts/aosp_api.py compare CarPropertyManager.subscribePropertyEvents --android 13,14,15,16
   python scripts/aosp_api.py permission android.permission.REBOOT --android 14
   ```
   `scripts/` is inside this skill's folder. Use `--tree <checkout>` when the project has its own AOSP source: a manufacturer's source beats Google's.
3. **Decide who may call it** with the two tables below. Both the API level and the permission must allow it.
4. **Read the code** when behaviour matters: threads, defaults, exceptions.
   ```bash
   python scripts/aosp_api.py source android.os.PowerManager --android 14 --grep "void reboot"
   ```
   The manager is only the client. The checks are in the service: [references/inside.md](references/inside.md).
5. **Offer the lowest level that works:** public API, then a different public way to the goal, then a system API. Say what each costs.
6. **Answer with proof:** the signature, level, permission, Android version, and the link to the source file.

## Level: is it there for this app?

| Level | Normal app | Preinstalled app built with `sdk_version: "system_current"` | Built with the platform (`platform_apis: true`) |
|---|---|---|---|
| public | yes | yes | yes |
| `@SystemApi` | no | yes | yes |
| module | no | no | as the module allows |
| `@TestApi` | no | no | tests only |
| hidden (`@hide`) | no: blocked or unstable | no | yes, but it can change in any release |

## Permission: may it be held?

| Protection level | Who gets it |
|---|---|
| `normal` | declare it in the manifest |
| `dangerous` | declare it and ask the user |
| `signature` | signed with the platform key |
| `signature\|privileged` | the same, or installed in `priv-app` **and** listed in a `privapp-permissions` file of that partition |

A public method can still need a permission that normal apps never get. `PowerManager.reboot` is one.

## Reading errors

| Error | Likely cause |
|---|---|
| `NoSuchMethodError`, `NoClassDefFoundError` | the device is older than the API: `compare`, then check `SDK_INT` |
| `Accessing hidden method ... denied` | a hidden API called by reflection: find a public one |
| `SecurityException: ... requires` | permission missing, not granted, or missing from the allowlist |
| "cannot find symbol" for a method that is in the source | built against the public SDK: it is a system or hidden API |
| Boot loop after adding a privileged app | a privileged permission is not in the allowlist: the log names it |
| `getSystemService` returns null | this device does not have that service |

## Limits of the script

- A missing `@RequiresPermission` does not prove that no permission is needed. Read the method's documentation or the service.
- "Behind flag" means that a build can have the API switched off.
- `14` reads the branch `android14-release`. A quarterly release has its own branch, such as `android14-qpr3-release`, and can differ.
- Lists for Wi-Fi, Connectivity and Bluetooth are included; other modules with their own list are not. "Not found" there means: look at [cs.android.com](https://cs.android.com).

## Safety rules for the agent

- Never suggest ways around the hidden API block or around a permission check in a shipped app. They break with updates and can get the app removed.
- Do not grant a privileged permission, sign with the platform key, or change SELinux to make a call work. Say what is needed and let the owner of the platform decide.
- Calls such as reboot, wipe or user removal: only on a test device, after asking.
- AOSP code is under its own licence. Link to it or quote a few lines; do not copy files into the project unasked.
