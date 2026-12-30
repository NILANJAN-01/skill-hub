# Car managers

From `Car.java` and the API lists of [packages/services/Car](https://android.googlesource.com/platform/packages/services/Car/+/refs/heads/android17-release/car-lib/), Android 10 to 17. Constants are in `android.car.Car`. **Any app** still needs the permission of each method.

- **Who:** *any app* (some methods), *system* (only `@SystemApi`: preinstalled apps).
- **Since:** first version whose API list has the class.
- **Optional:** a car may lack it: check `isFeatureEnabled`.

## For any app

| Manager | Constant | Since | Public part | Only for system apps |
|---|---|---|---|---|
| `CarPropertyManager` | `PROPERTY_SERVICE` | 10 | read, write and watch vehicle properties; the permission depends on the property | - |
| `CarUxRestrictionsManager` | `CAR_UX_RESTRICTION_SERVICE` | 10 | current limits, listener | change the rules |
| `CarAppFocusManager` | `APP_FOCUS_SERVICE` | 10 | own or watch navigation focus | who owns it |
| `CarPackageManager` | `PACKAGE_SERVICE` | 10 | is an activity allowed while driving | blocking policy |
| `CarAudioManager` | `AUDIO_SERVICE` | 10 | is a feature on, volume callback | groups, zones, mirroring, volume |
| `CarPowerManager` | `POWER_SERVICE` | 10 | read and watch the power policy | power state, policy changes |
| `CarOccupantZoneManager` | `CAR_OCCUPANT_ZONE_SERVICE` | 11 | who sits where, their displays and users | assign users to zones |
| `CarWatchdogManager` | `CAR_WATCHDOG_SERVICE` | 11 | own storage use, overuse listener | health checks, limits of others |
| `CarRemoteAccessManager` (optional) | `CAR_REMOTE_ACCESS_SERVICE` | 14 | run tasks while the car sleeps | schedule wake-ups |

## For system apps only

| Manager | Constant | Since | For |
|---|---|---|---|
| `CarUserManager` | `CAR_USER_SERVICE` | 11 | user switch events, create, start, stop users |
| `CarMediaManager` | `CAR_MEDIA_SERVICE` | 11 | the active media source |
| `CarInputManager` | `CAR_INPUT_SERVICE` | 12 | rotary knob and keys (the class itself is public) |
| `CarDevicePolicyManager` | `CAR_DEVICE_POLICY_SERVICE` | 12 | users, for device owners |
| `CarActivityManager` | `CAR_ACTIVITY_SERVICE` | 13 | tasks on displays, embedded apps, system UI |
| `CarPerformanceManager` | `CAR_PERFORMANCE_SERVICE` | 14 | thread priority |
| `CarBugreportManager` | `CAR_BUGREPORT_SERVICE` | 14 | bug reports |
| `CarWifiManager` | `CAR_WIFI_SERVICE` | 15 | tethering settings |
| `CarDrivingStateManager` | `CAR_DRIVING_STATE_SERVICE` | 10 | parked, idling, moving |
| `CarProjectionManager` | `PROJECTION_SERVICE` | 10 | phone projection |
| `CarNavigationStatusManager` (optional) | `CAR_NAVIGATION_SERVICE` | 10 | next turn on the cluster |
| `ClusterHomeManager` (optional) | `CLUSTER_HOME_SERVICE` | 15 | the instrument cluster |
| `CarTelemetryManager` (optional) | `CAR_TELEMETRY_SERVICE` | 13 | metrics |
| `CarOccupantConnectionManager` (optional) | `CAR_OCCUPANT_CONNECTION_SERVICE` | 14 | app to app between seats |
| `CarRemoteDeviceManager` (optional) | `CAR_REMOTE_DEVICE_SERVICE` | 14 | power and apps of other zones |
| `CarDiagnosticManager` (optional) | `DIAGNOSTIC_SERVICE` | 10 | diagnostic frames |
| `CarStorageMonitoringManager` (optional) | `STORAGE_MONITORING_SERVICE` | 10 | flash wear |
| `VmsClientManager` (optional) | `VEHICLE_MAP_SERVICE` | 11 | map data messages |

`OccupantAwarenessManager` is hidden.

## Deprecated: do not use in new code

| Old | Use |
|---|---|
| `CarSensorManager`, `CarHvacManager`, `CarCabinManager`, `CarVendorExtensionManager` | `CarPropertyManager` |
| `CarInstrumentClusterManager` | `CarNavigationStatusManager`, `ClusterHomeManager` |
| `CarEvsManager` (newer source) | the Camera2 API |
| `Car.createCar` with a `ServiceConnection` | `createCar` with a lifecycle listener |

## Differences between versions

| API | Android |
|---|---|
| `Car.isFeatureEnabled` | 11 and later |
| `CarPropertyManager.getPropertiesAsync` | 14 and later |
| `CarPropertyManager.subscribePropertyEvents` | 15 and later; `registerCallback` before, deprecated from 15 |
| `CarUxRestrictionsManager.registerListenerForUiContext` | behind a flag in the Android 17 QPR2 source, where `registerListener` is deprecated |

To support both sides:

```kotlin
val ok = if (Build.VERSION.SDK_INT >= 35) {
    manager.subscribePropertyEvents(id, callback)
} else {
    manager.registerCallback(callback, id, CarPropertyManager.SENSOR_RATE_ONCHANGE)
}
```

## Permissions a normal app can hold

All start with `android.car.permission.`. From the Android 17 QPR2 source; older versions have fewer.

| Level | Permissions |
|---|---|
| Declare only (`normal`) | `CAR_INFO`, `CAR_POWERTRAIN`, `CAR_ENERGY_PORTS`, `CAR_EXTERIOR_ENVIRONMENT`, `READ_CAR_DISPLAY_UNITS`, `CONTROL_CAR_DISPLAY_UNITS`, `READ_CAR_POWER_POLICY`, `USE_REMOTE_ACCESS` |
| Declare and ask (`dangerous`) | `CAR_SPEED`, `CAR_ENERGY`, `READ_CAR_SEATS`, `READ_CAR_EXTERIOR_LIGHTS`, `READ_CAR_HORN`, `READ_CAR_PEDALS`, `READ_BRAKE_INFO`, and with the ending `_3P`: `CAR_MILEAGE_3P`, `CAR_TIRES_3P`, `CAR_DRIVING_STATE_3P`, `CAR_ENGINE_DETAILED_3P`, `READ_CAR_STEERING_3P`, `READ_WINDSHIELD_WIPERS_3P` |

Nearly all others (climate, doors, windows, volume, power) are `signature|privileged`: for preinstalled apps only. A store or a car maker can limit even the ones above.

## Where the code is

In `packages/services/Car`: managers in `car-lib/src/android/car/`, services in `service/src/com/android/car/`.

| Topic | Service |
|---|---|
| Start and list of all services | `ICarImpl.java` |
| Properties | `CarPropertyService.java`, then `hal/VehicleHal.java` |
| Audio | `audio/CarAudioService.java` |
| Power, garage mode | `power/CarPowerManagementService.java`, `garagemode/` |
| Driving limits | `CarUxRestrictionsManagerService.java`, `pm/CarPackageManagerService.java` |
| Users, zones | `user/CarUserService.java`, `CarOccupantZoneService.java` |
| Tasks and displays | `am/CarActivityService.java` |
| Watchdog | `watchdog/CarWatchdogService.java` |
| Cluster | `cluster/ClusterHomeService.java` |
