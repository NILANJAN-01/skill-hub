# Sync, build and modules

Official pages: [download](https://source.android.com/docs/setup/download), [build](https://source.android.com/docs/setup/build/building), [Cuttlefish](https://source.android.com/docs/devices/cuttlefish/get-started), [Soong modules](https://source.android.com/docs/setup/build).

## Sync

```sh
repo init --partial-clone --no-use-superproject -b android-latest-release -u https://android.googlesource.com/platform/manifest
repo sync -c -j8
```

- From 2026, source is published to AOSP in the second and fourth quarter. Google recommends the `android-latest-release` branch for building and contributing; it always points to the most recent release.
- For a product, use the branch or tag the project names, never "latest".
- A sync needs hundreds of gigabytes. Check free space first.

## Choose a target

`lunch product_name-release_config-build_variant`. Older branches use `product-variant` without the middle part. Run `lunch` with no argument to list common targets.

| Variant | For |
|---|---|
| `userdebug` | Development close to production behaviour; root available |
| `eng` | Fast daily builds; do not measure performance on it |
| `user` | What ships. Check final behaviour here |

Show the current target: `echo "$TARGET_PRODUCT-$TARGET_BUILD_VARIANT"`.

## Add a module

1. Find a similar module in the same directory tree and copy its `Android.bp` shape.
2. Set the partition on purpose: `vendor: true`, `product_specific: true` or `system_ext_specific: true`. The default is system.
3. Building a module does not put it on the device. Add it to `PRODUCT_PACKAGES` in the product's makefile.
4. Give it a test module, and an entry in `TEST_MAPPING` so it runs before submit.

## Build errors

| Symptom | Look at |
|---|---|
| `lunch: command not found` | `source build/envsetup.sh` was not run in this shell, or the shell is not bash or zsh |
| Read-only file system (Android 17 and later) | The source tree is read-only during a build. Write to the output folder instead. `BUILD_BROKEN_SRC_DIR_RW_ALLOWLIST` is a temporary way out |
| Module not found | Search `Android.bp` files for the exact `name:`; check namespaces and that its repository is in the manifest |
| Visibility or link-type error | You crossed the system and vendor boundary or used a private library. Use an allowed interface; do not widen visibility without the owner |
| Module builds but is not on the device | Missing from `PRODUCT_PACKAGES`, or on another partition |
| API check fails | A public or system API changed. Follow the command printed in the message, and have the API reviewed |

Read the **first** error, not the last. Keep the whole log in a file.
