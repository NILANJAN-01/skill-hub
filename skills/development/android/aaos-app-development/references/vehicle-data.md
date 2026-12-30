# Vehicle data and driving

Sources: [CarPropertyManager](https://developer.android.com/reference/android/car/hardware/property/CarPropertyManager), [VehiclePropertyIds](https://developer.android.com/reference/android/car/VehiclePropertyIds), [CarHardwareManager](https://developer.android.com/training/cars/apps/library/car-hardware-api), [driving state](https://source.android.com/docs/automotive/driver_distraction/consume).

## UX restrictions

`android { useLibrary("android.car") }` makes `android.car` available. Call it only on a car: check `packageManager.hasSystemFeature(PackageManager.FEATURE_AUTOMOTIVE)`.

```kotlin
val car = Car.createCar(context) ?: return
val manager = car.getCarManager(Car.CAR_UX_RESTRICTION_SERVICE) as? CarUxRestrictionsManager ?: return

fun apply(r: CarUxRestrictions) { if (r.isRequiresDistractionOptimization) player.pause() }

manager.registerListener { apply(it) }
apply(manager.currentCarUxRestrictions)      // the listener reports changes only

// when done:
manager.unregisterListener()
car.disconnect()
```

Default states: **parked** has no limits; **idling** (not in Park, speed 0) blocks video and setup; **moving** has all limits. Car makers can change this. Only screens approved for driving need `activeRestrictions` (a bit mask such as `UX_RESTRICTIONS_NO_VIDEO`).

`CarDrivingStateManager` is a system API that normal apps cannot use.

The Android 17 QPR2 source deprecates `registerListener` and `currentCarUxRestrictions` for versions that take a UI context (`registerListenerForUiContext`), still behind a flag. Older cars have only the ones above.

## Read a property

```kotlin
val properties = car.getCarManager(Car.PROPERTY_SERVICE) as CarPropertyManager

val callback = object : CarPropertyManager.CarPropertyEventCallback {
    override fun onChangeEvent(value: CarPropertyValue<*>) {
        speed = if (value.status == CarPropertyValue.STATUS_AVAILABLE) value.value as Float else null
    }
    override fun onErrorEvent(propertyId: Int, areaId: Int) { speed = null }
}

val id = VehiclePropertyIds.PERF_VEHICLE_SPEED
val ok = if (Build.VERSION.SDK_INT >= 35) {
    properties.subscribePropertyEvents(id, callback)
} else {
    properties.registerCallback(callback, id, CarPropertyManager.SENSOR_RATE_NORMAL)
}
if (!ok) showUnavailable()                   // not supported, or no permission
// when done:
if (Build.VERSION.SDK_INT >= 35) properties.unsubscribePropertyEvents(callback) else properties.unregisterCallback(callback)
```

- `subscribePropertyEvents` exists from Android 15 (API 35) and replaces `registerCallback`, which is deprecated there. Cars with Android 14 or older have only the old one, and many are on the road.
- `getCarPropertyConfig(id) == null` means that the car does not have it, or that you may not read it.
- Read and write away from the main thread: a call can take seconds.
- Units are fixed: `PERF_VEHICLE_SPEED` is in metres per second. Convert for display with the unit the driver chose.
- `GEAR_SELECTION` is what the driver selected; `CURRENT_GEAR` is what the gearbox does.
- Many properties exist per area (seat, window, zone): use the area IDs from the config, never fixed numbers.

| Data | Permission | Kind |
|---|---|---|
| Speed | `android.car.permission.CAR_SPEED` | ask at run time |
| Gear, parking brake | `android.car.permission.CAR_POWERTRAIN` | granted at install |
| Fuel and battery level | `android.car.permission.CAR_ENERGY` | ask at run time |
| Odometer | - | not for apps from Google Play |

The reference page of each property names its permission. Some are for system apps only, and a car maker's own properties need its agreement.

## With the Car App Library

```kotlin
val carInfo = carContext.getCarService(CarHardwareManager::class.java).carInfo
val listener = OnCarDataAvailableListener<EnergyLevel> { data ->
    range = data.rangeRemainingMeters.takeIf { it.status == CarValue.STATUS_SUCCESS }?.value
}
carInfo.addEnergyLevelListener(carContext.mainExecutor, listener)
// when done:
carInfo.removeEnergyLevelListener(listener)
```

Permission names differ: `com.google.android.gms.permission.CAR_SPEED` is for Android Auto, `android.car.permission.CAR_SPEED` for AAOS.
