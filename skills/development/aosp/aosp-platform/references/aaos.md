# Android Automotive OS

Official pages: [Vehicle HAL](https://source.android.com/docs/automotive/vhal), [special properties](https://source.android.com/docs/automotive/vhal/special-properties), [driver distraction](https://source.android.com/docs/automotive/driver_distraction/guidelines).

## The path of a vehicle signal

App → `CarPropertyManager` → CarService → Vehicle HAL (VHAL) → vehicle network or its simulator.

When a value is wrong, find the first place on this path where it is wrong. Do not start in the app.

## Vehicle properties

- Look for an existing system property first. A vendor property is the last resort and must not copy one that exists in `VehiclePropertyIds`.
- A vendor property needs: group `VENDOR`, the right area type, the right value type, a unique ID, and a short description in `configString`.
- The default permission for vendor properties is `android.car.Car.PERMISSION_VENDOR_EXTENSION`. Finer permissions use `SUPPORT_CUSTOMIZE_VENDOR_PERMISSION`.
- Java code reads through `CarPropertyManager`; native code through `libvhalclient`. Do not change other car APIs for it.
- Since Android 13 the VHAL is AIDL (`IVehicle.aidl`). New implementations must use AIDL; new properties are added only there.
- Avoid large or frequent `BYTES` values: they slow the whole path.

For each property, write down: ID, type, area, access (read, write), change mode (static, on change, continuous), unit, range, permission, and what "unavailable" means. Handle unavailable and error states in every client.

## Driver distraction

- While driving restrictions are active, an activity keeps running or starts only if its manifest marks it as distraction optimised (`distractionOptimized` metadata).
- The platform checks the declaration, not the truth. Marking a screen that breaks the guidelines is a safety problem and needs a person's approval.
- Listen for UX restriction changes and adapt at once: shorten lists, stop video, disable the keyboard.
- Test the change **while the screen is open**, in both directions.

## Users and power

- A headless system user runs in the background and people use other users. "Current user" is not user 0. Test user switching and the guest user.
- The device suspends instead of rebooting. Test resume after a long sleep, and work that was cut off.

## Testing without a car

- Use an automotive emulator or a virtual device with an automotive target. Run `lunch` without arguments to see the targets of your branch.
- Inject property values through the project's VHAL debug interface: `adb shell dumpsys car_service` lists what this build supports.
- Name the display when taking screenshots or sending input on a car with several displays.
- State clearly what was proven on an emulator and what still needs a bench or a vehicle.
