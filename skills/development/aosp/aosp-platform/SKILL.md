---
name: aosp-platform
description: "Work on Android platform code (AOSP) and Android Automotive OS (AAOS): sync, lunch and build, add modules in Android.bp, change framework or CarService code, AIDL HALs and the Vehicle HAL, SELinux denials, VINTF, and test with atest and CTS. Use when building AOSP, changing system or vendor code, or fixing avc denied."
license: MIT
compatibility: Building needs a Linux machine and a synced AOSP tree. Reading and editing work anywhere. Checked against source.android.com in December 2026; commands were not run in an AOSP tree.
metadata:
  title: "AOSP and AAOS platform development"
  category: aosp-tools
---

# AOSP and AAOS platform development

**The failure this prevents:** app-developer habits in platform code: guessed module names, a loosened SELinux policy, an edited frozen interface, and a two-hour build to discover it.

## When to use

- Building AOSP or AAOS, or changing framework, CarService, system app, HAL, init or policy code.
- `avc: denied`, a missing VINTF entry, `lunch` or Soong errors, a service that does not start.

## When NOT to use

- An ordinary app: `android-app-development`. A car app: `aaos-app-development`. Its build: `gradle-android`.
- Finding an API and who may call it: `android-platform-apis`. Using a car manager: `car-service-apis`.
- Reading a crash log: `android-logcat-analyzer`. Device commands: `adb-tool`.

## Procedure

1. **Establish the ground.** Find and state: Android version and branch, product and release configuration, partition of the change (system, system_ext, product or vendor), and how the project builds. A vendor's own docs win over this skill.
2. **Search the tree, do not recall it.** Module names, flags and service names differ between releases. Find the nearest existing example in the same tree and follow it.
3. **Choose the lowest-impact place:** public API, then system API, then a new interface. Changing an existing interface comes last.
4. **Build small.** Build the module, not the image:
   ```sh
   source build/envsetup.sh
   lunch aosp_cf_x86_64_only_phone-aosp_current-userdebug   # product-release_config-variant
   m nothing            # parses and checks the build files only
   m MyModule
   ```
   Run `source` and `lunch` again in each new shell. Details: [references/build.md](references/build.md).
5. **Put it on a test device or virtual device** the way the project does. Ask before flashing or remounting a shared device.
6. **Test narrowly, then widely:**
   ```sh
   atest FrameworksServicesTests:ScreenDecorWindowTests#testFlagChange
   atest path/to/changed/dir       # tests found in that folder
   ```
   Then the TEST_MAPPING tests, and the CTS or VTS modules that cover the area.
7. **Check the log** for new `avc: denied`, crashes and boot warnings, on a build where `adb shell getenforce` prints `Enforcing`.

**Finished when:** the module builds, its tests pass on a named build, and the change adds no SELinux denial or VINTF error.

## By topic

| Task | Read |
|---|---|
| Sync, targets, build errors, adding a module | [references/build.md](references/build.md) |
| AIDL and HAL changes, VINTF, SELinux | [references/hal-and-selinux.md](references/hal-and-selinux.md) |
| CarService, vehicle properties, driver distraction | [references/aaos.md](references/aaos.md) |

## Safety rules for the agent

- **Never** answer a denial with `setenforce 0`, a `permissive` domain, or pasted `audit2allow` output. Find out why the access happens.
- **Never edit a frozen AIDL version.** Change the current version and let the build tell you what to update.
- Do not run `repo sync`, `repo forall`, `m clean` or a wipe without asking: they can cost hours or lose local work.
- Never write vehicle properties, flash, or unlock a bootloader on a real vehicle or shared bench without explicit approval.
- Code may be confidential vendor source. Do not paste it into outside services.
