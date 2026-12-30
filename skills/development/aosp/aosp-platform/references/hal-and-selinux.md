# HALs, VINTF and SELinux

Official pages: [Stable AIDL](https://source.android.com/docs/core/architecture/aidl/stable-aidl), [VINTF](https://source.android.com/docs/core/architecture/vintf), [Validate SELinux](https://source.android.com/docs/security/features/selinux/validate).

## Changing an AIDL HAL

1. Find the `aidl_interface` module. `stability: "vintf"` means it is a contract between system and vendor.
2. Edit only the current, unfrozen files. Frozen versions are stored under `aidl_api/<name>/` and must not change.
3. Stay compatible: add methods and fields at the end; do not remove, reorder or change types.
4. Run `m <name>-update-api`. When the version is final, its owner runs `m <name>-freeze-api`. An unfrozen interface cannot ship on a release device.
5. Clients must work with older servers. Check the interface version, or handle "unknown transaction".
6. Update the implementation, the device manifest and the framework compatibility matrix together.

New HALs use AIDL. HIDL is for existing interfaces only.

## A new vendor service needs all of these

| Piece | If it is missing |
|---|---|
| Binary or APEX in `PRODUCT_PACKAGES` | Not on the device |
| `.rc` file with user, group and class | Never starts, or starts with too many rights |
| VINTF manifest fragment | Registration is refused or the client cannot find it |
| SELinux domain, file label and service label | `avc: denied` |
| VTS or module test | The next update breaks it unnoticed |

## Reading a denial

```text
avc: denied { connectto } for pid=2671 comm="ping" path="/dev/socket/dnsproxyd"
  scontext=u:r:shell:s0 tcontext=u:r:netd:s0 tclass=unix_stream_socket
```

`scontext` is who, `tcontext` is what, `tclass` and the braces are the action. Here the `shell` domain tried to connect to a socket owned by `netd`.

```sh
adb shell getenforce
adb shell su root dmesg | grep 'avc: '
adb shell auditctl -r 0        # the kernel limits repeated messages after boot; this shows all of them
```

Ask in this order:

1. **Should this happen at all?** Often the code is wrong: a wrong path, a leaked file descriptor, a debug call.
2. **Is the label wrong?** A new file, property or service that has a generic label (`vendor_file`, `default_prop`, `default_android_service`) needs its own label, not a wider rule.
3. **Is there a macro or attribute for it?** Look at how a similar service does it.
4. **Only then a rule:** smallest set of permissions, exact type, in the policy of the partition that owns the code.

If the build stops on `neverallow`, the design is not allowed. Change the design, not the `neverallow`.
