# Automated tests for car apps

## Template screens, without a car

Library: `androidx.car.app:app-testing`, with Robolectric, in `src/test`. Classes: [testing package](https://developer.android.com/reference/androidx/car/app/testing/package-summary).

```kotlin
@RunWith(RobolectricTestRunner::class)
class PlacesScreenTest {
    private val carContext = TestCarContext.createCarContext(ApplicationProvider.getApplicationContext())

    @Test
    fun showsTheNearestPlaces() {
        val screen = PlacesScreen(carContext, FakePlaces(listOf(place("Charger A"))))
        val controller = ScreenController(screen).moveToState(Lifecycle.State.STARTED)

        val template = controller.templatesReturned.last() as ListTemplate

        assertEquals("Charger A", (template.singleList!!.items.first() as Row).title.toString())
    }
}
```

`SessionController(session, carContext, intent)` does the same for a whole session: use it for deep links and the first screen. Test loading, empty, error, and that no path needs more than five templates.

## Vehicle data and restrictions, without a car

Put the car classes behind an interface of your own, and test with a fake:

```kotlin
interface DrivingLimits { val restricted: StateFlow<Boolean> }
interface VehicleSpeed { val metresPerSecond: Flow<Float?> }     // null: not available
```

Only the small class that implements them needs a device test.

## The driving change, on the emulator

```kotlin
@RunWith(AndroidJUnit4::class)
class DrivingTest {
    private val device = UiDevice.getInstance(InstrumentationRegistry.getInstrumentation())
    private val app = "com.example.video"

    private fun drivingState(state: String) = device.executeShellCommand("cmd car_service emulate-driving-state $state")

    @Before fun park() { drivingState("park") }
    @After fun parkAgain() { drivingState("park") }

    @Test
    fun videoStopsWhenTheCarMoves() {
        openVideoAndPlay()

        drivingState("drive")

        assertTrue("still visible while driving", device.wait(Until.gone(By.pkg(app).depth(0)), 5_000))
        assertFalse("audio still plays", isPlaying())
    }
}
```

- `openVideoAndPlay()` and `isPlaying()` are yours: read the state from the player or the media session, not from a picture.
- Wait for the condition, never for a fixed time. The block needs a moment to appear.
- Always park again in `@After`, or every later test in the run fails.
- Before the first test, assert that `pm has-feature android.hardware.type.automotive` is true, so that the test cannot pass on a phone.
- The shell in a test has adb's rights, so this too needs an image without Google Play.

## In CI

Start the same car image each time, without a window. Turn off animations, keep `logcat` and a screenshot from each failure, and run the driving tests one after another: the driving state belongs to the whole device.
