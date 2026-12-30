# Manifests for Android Automotive OS

Sources: [templated apps](https://developer.android.com/training/cars/platforms/automotive-os), [media](https://developer.android.com/training/cars/media/automotive-os), [parked apps](https://developer.android.com/training/cars/parked/automotive-os), [distribution](https://developer.android.com/training/cars/distribute).

## All apps

```xml
<uses-feature android:name="android.hardware.type.automotive" android:required="true" />
<uses-feature android:name="android.hardware.wifi" android:required="false" />
<uses-feature android:name="android.hardware.screen.portrait" android:required="false" />
<uses-feature android:name="android.hardware.screen.landscape" android:required="false" />
<uses-feature android:name="android.hardware.camera" android:required="false" />
```

The last four may be left out when nothing requires them. A Wi-Fi or camera permission, or a fixed `screenOrientation`, requires one silently, also from a library. Then Google Play hides the app from cars that lack it.

| Category | `automotive` feature | Play track |
|---|---|---|
| Media, templated | `true`, or `required` left out | the Automotive OS track only |
| Video, games, browsers, one build for phone and car | `false` | mobile |
| Video, games, browsers, own car build | any | the Automotive OS track |

Do not put `com.google.android.gms.car.application` in the car module: it belongs to Android Auto.

Play's minimum target since 31 August 2026: API 35 for AAOS (36 for phones). It rises each year, so check the [current rule](https://developer.android.com/google/play/requirements/target-sdk).

## Templated app (navigation, points of interest, smart home, weather)

`minSdk` 29. Libraries: `androidx.car.app:app` in the shared module, `app-automotive` in the car module.

```xml
<uses-feature android:name="android.software.car.templates_host" android:required="true" />
<application>
  <meta-data android:name="com.android.automotive" android:resource="@xml/automotive_app_desc" />

  <service android:name=".MyCarAppService" android:exported="true">
    <intent-filter>
      <action android:name="androidx.car.app.CarAppService" />
      <category android:name="androidx.car.app.category.POI" />
    </intent-filter>
  </service>

  <activity
      android:name="androidx.car.app.activity.CarAppActivity"
      android:exported="true"
      android:launchMode="singleTask"
      android:theme="@android:style/Theme.DeviceDefault.NoActionBar"
      android:label="@string/app_name">
    <intent-filter>
      <action android:name="android.intent.action.MAIN" />
      <category android:name="android.intent.category.LAUNCHER" />
    </intent-filter>
    <meta-data android:name="distractionOptimized" android:value="true" />
  </activity>
</application>
```

`res/xml/automotive_app_desc.xml`:

```xml
<automotiveApp><uses name="template" /></automotiveApp>
```

This library activity is the one place where `distractionOptimized` is right without a review of your own: the car draws its content.

### Code

```kotlin
class MyCarAppService : CarAppService() {
    override fun createHostValidator(): HostValidator =
        if (applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE != 0) {
            HostValidator.ALLOW_ALL_HOSTS_VALIDATOR
        } else {
            HostValidator.Builder(applicationContext)
                .addAllowedHosts(androidx.car.app.R.array.hosts_allowlist_sample)
                .build()
        }

    override fun onCreateSession(sessionInfo: SessionInfo): Session = MySession()
}

class MySession : Session() {
    override fun onCreateScreen(intent: Intent): Screen = PlacesScreen(carContext)
}
```

- A task may send five templates. The last must be a navigation, pane, message, media playback, sign-in or long message template. Beyond the limit, the car shows an error and closes the app.
- A refresh of the same template type with the same main content does not count. Going back gives steps back.
- See the count in the log: `adb shell setprop log.tag.CarApp.H.Dis VERBOSE`.
- Do not use `carContext` in a `Session` constructor or property initialiser.

## Media app

`minSdk` 28. A media browser service, `automotive_app_desc.xml` with `<uses name="media" />`, and `android:appCategory="audio"`.

- No activity with `MAIN` or `LAUNCHER`: the car draws the player.
- Sign-in and settings activities are allowed, for a parked car only: no `distractionOptimized`.
- A settings activity handles `android.intent.action.APPLICATION_PREFERENCES` and is exported, so check the data in its intent.

Media apps built with templates have other rules: see [templated media](https://developer.android.com/training/cars/apps/media).

## Video, games and browsers

- `android:appCategory="video"` or `"game"`.
- No activity with `distractionOptimized`.
- Pause video **and** audio in `onPause()`, and do not start again before `onResume()`, not even from a media button.
- Support portrait and landscape. Place content with window insets, never with fixed margins.
- The app must be usable without a system back button.
