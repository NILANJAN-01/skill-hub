# Test recipes

Sources: [coroutine tests](https://developer.android.com/kotlin/coroutines/test), [Compose tests](https://developer.android.com/develop/ui/compose/testing), [Robolectric](https://developer.android.com/training/testing/local-tests/robolectric), [managed devices](https://developer.android.com/studio/test/gradle-managed-devices). Take versions from the project or the library's release page.

## ViewModel

```kotlin
class MainDispatcherRule(
    private val dispatcher: TestDispatcher = UnconfinedTestDispatcher(),
) : TestWatcher() {
    override fun starting(description: Description) = Dispatchers.setMain(dispatcher)
    override fun finished(description: Description) = Dispatchers.resetMain()
}

class OrdersViewModelTest {
    @get:Rule val mainDispatcherRule = MainDispatcherRule()
    private val repository = FakeOrdersRepository()

    @Test
    fun `shows an error when loading fails`() = runTest {
        val viewModel = OrdersViewModel(repository)
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) { viewModel.uiState.collect {} }

        repository.fail(IOException())

        assertEquals(OrdersUiState.Error(canRetry = true), viewModel.uiState.value)
    }
}
```

The collector in `backgroundScope` is needed for `stateIn(WhileSubscribed)`; it is cancelled when the test ends.

## Compose screen

```kotlin
@RunWith(AndroidJUnit4::class)
class OrdersScreenTest {
    @get:Rule val compose = createComposeRule()

    @Test
    fun cancelSendsTheOrderId() {
        var cancelled: OrderId? = null
        compose.setContent {
            OrdersScreen(OrdersUiState.Content(listOf(order(id = 7))), onOpen = {}, onCancel = { cancelled = it })
        }

        compose.onNodeWithText("Cancel").performClick()

        assertEquals(OrderId(7), cancelled)
    }
}
```

In `src/test` this runs on Robolectric. The module needs:

```kotlin
android { testOptions { unitTests { isIncludeAndroidResources = true } } }
```

and `ui-test-junit4`, `androidx.test.ext:junit` and `robolectric` as `testImplementation`, and `ui-test-manifest` as `debugImplementation`.

- Print what the test sees: `compose.onRoot().printToLog("TREE")`.
- Rotation: `StateRestorationTester(compose)`, then `emulateSavedInstanceStateRestore()`.
- Wait for work outside Compose: `compose.waitUntil(5_000) { condition }`.

## Room migration

```kotlin
@get:Rule val helper = MigrationTestHelper(InstrumentationRegistry.getInstrumentation(), AppDatabase::class.java)

@Test
fun from1To2KeepsTheOrders() {
    helper.createDatabase(DB, 1).use { it.execSQL("INSERT INTO orders (id, name) VALUES (1, 'Tea')") }
    helper.runMigrationsAndValidate(DB, 2, true, MIGRATION_1_2).use { db ->
        db.query("SELECT name FROM orders").use { c -> assertTrue(c.moveToFirst()); assertEquals("Tea", c.getString(0)) }
    }
}
```

Room must export its schemas, and the test must be able to read that folder.

## Hilt on a device

`@HiltAndroidTest`, a `HiltAndroidRule(this)` with `order = 0` before the Compose rule, and a runner that starts `HiltTestApplication`. Replace a module with `@TestInstallIn(components = [...], replaces = [...])`.

## Managed device for CI

```kotlin
android { testOptions { managedDevices { localDevices {
    create("pixel2api30") {
        device = "Pixel 2"
        apiLevel = 30                    // 27 or higher
        systemImageSource = "aosp-atd"   // small image for tests; not for screenshots that need the GPU
    }
} } } }
```

```bash
./gradlew :app:pixel2api30DebugAndroidTest -Pandroid.testoptions.manageddevices.emulator.gpu=swiftshader_indirect
```

The last option is for servers without a graphics card, such as GitHub Actions. In PowerShell put it in quotes.
