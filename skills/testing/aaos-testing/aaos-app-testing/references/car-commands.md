# Car commands for tests

Checked in [CarShellCommand.java](https://android.googlesource.com/platform/packages/services/Car/+/refs/heads/main/service/src/com/android/car/CarShellCommand.java) for Android 14, Android 17 and `main`. A car maker or an older version can differ: `adb shell cmd car_service -h` lists what your image has. They need a userdebug image, which the emulator images without Google Play are.

## Driving

| Command | Effect |
|---|---|
| `adb shell cmd car_service emulate-driving-state drive` | Sets speed, gear and releases the parking brake |
| `... emulate-driving-state park` | Speed 0, gear P. Also: `reverse`, `neutral` |
| `... enable-uxr true` / `false` | App blocking on or off. Always leave it on |
| `... get-do-activities com.example.app` | Activities allowed while driving. For a video app the list must be empty |
| `... day-night-mode night` | `day`, `night`, `sensor` (automatic) |

## Vehicle properties

```bash
adb shell cmd car_service get-carpropertyconfig 0x11600207           # does this image have it?
adb shell cmd car_service get-property-value 0x11600207 0
adb shell cmd car_service inject-vhal-event 0x11600207 0 13.9        # property, area, value: 50 km/h
adb shell cmd car_service inject-error-event 0x11600207 0 2          # property, area, error code
adb shell cmd car_service inject-continuous-events 0x11600207 10,20,30 -s 5 -d 10
```

| Property | ID | Type |
|---|---|---|
| `PERF_VEHICLE_SPEED` | `0x11600207` | metres per second |
| `GEAR_SELECTION` | `0x11400400` | neutral 1, reverse 2, park 4, drive 8 |
| `PARKING_BRAKE_ON` | `0x11200402` | true or false |

Other IDs: [VehiclePropertyIds](https://developer.android.com/reference/android/car/VehiclePropertyIds), or `get-carpropertyconfig` without an ID.

An injected value only changes what the car service reports. The simulated vehicle can send its own value again a moment later. For a stable value, inject it repeatedly or set it in the emulator's *Car data* panel.

For each property that the app uses, try: a normal value, the lowest and highest, a value outside the range, an error, no permission, not in this car, and a change while the app is in the background.

## Power and users

```bash
adb shell cmd car_service suspend --simulate      # then: resume
adb shell cmd car_service garage-mode on          # background jobs run; then: off
adb shell pm list users
adb shell am switch-user 11
```

Simulated sleep can cut the adb connection for a moment. The current user of a car is not user 0.

## Screens

```bash
adb shell cmd overlay list | grep rro
adb shell cmd overlay enable com.android.systemui.rro.left         # system bar on the left; also: right, bottom
adb shell cmd overlay enable com.android.internal.display.cutout.emulation.free_form
adb shell cmd overlay disable com.android.systemui.rro.left
adb shell dumpsys display | grep mDisplayId
adb shell screencap -d <physical display id> -p /sdcard/s.png
```

Overlays work on the configurable profiles (1080p landscape, large portrait, ultrawide). Google recommends 1080p landscape with the bar on the left or right, and ultrawide with the bar on the left and `com.android.internal.emulation.automotive_ultrawide_cutout`.

Rotary knob: the *Car rotary* panel, or `adb shell cmd car_service inject-rotary -c true`.
