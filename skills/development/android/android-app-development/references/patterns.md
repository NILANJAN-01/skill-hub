# Android patterns

Based on Google's [architecture recommendations](https://developer.android.com/topic/architecture/recommendations). Use the project's own pattern when it has one.

## ViewModel with one state

```kotlin
sealed interface OrdersUiState {
    data object Loading : OrdersUiState
    data class Content(val orders: List<Order>) : OrdersUiState
    data class Error(val canRetry: Boolean) : OrdersUiState
}

@HiltViewModel
class OrdersViewModel @Inject constructor(
    private val repository: OrdersRepository,
) : ViewModel() {
    val uiState: StateFlow<OrdersUiState> = repository.orders
        .map<List<Order>, OrdersUiState> { OrdersUiState.Content(it) }
        .catch { emit(OrdersUiState.Error(canRetry = true)) }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), OrdersUiState.Loading)

    fun cancel(id: OrderId) {
        viewModelScope.launch { repository.cancel(id) }
    }
}
```

`WhileSubscribed(5_000)` stops the work five seconds after the last screen leaves, so a rotation does not restart it. After `catch` the flow has ended: a retry needs a new one.

## Screen in two parts

```kotlin
@Composable
fun OrdersRoute(viewModel: OrdersViewModel = hiltViewModel(), onOpen: (OrderId) -> Unit) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    OrdersScreen(uiState, onOpen, viewModel::cancel)
}

@Composable
fun OrdersScreen(uiState: OrdersUiState, onOpen: (OrderId) -> Unit, onCancel: (OrderId) -> Unit) { /* ... */ }
```

The second part has no ViewModel, so previews and tests can show each state.

## Repository

```kotlin
class DefaultOrdersRepository @Inject constructor(
    private val dao: OrderDao,
    private val api: OrdersApi,
    @IoDispatcher private val io: CoroutineDispatcher,
) : OrdersRepository {
    override val orders: Flow<List<Order>> = dao.observeAll().map { rows -> rows.map(OrderEntity::toModel) }

    override suspend fun refresh() = withContext(io) { dao.replaceAll(api.orders().map(OrderDto::toEntity)) }
}
```

The database is the one source of truth; the network only fills it. `@IoDispatcher` is a qualifier the project defines.

## Errors and cancellation

```kotlin
try {
    repository.refresh()
} catch (e: CancellationException) {
    throw e
} catch (e: IOException) {
    _uiState.update { it.copy(message = R.string.offline) }
}
```

## Find the cause

| Symptom | Look at |
|---|---|
| Input is lost on rotation | `remember` where `rememberSaveable` or a ViewModel is needed |
| Input is lost only after a long time in the background | process death: `SavedStateHandle` |
| The screen loads twice | work started in a composable body, or in both `init` and `LaunchedEffect` |
| `LaunchedEffect` uses an old value | its key, or `rememberUpdatedState` |
| A list jumps or loses state | no stable `key` |
| Endless recomposition | state written while composing, or a new object made on each pass |
| Battery use in the background | a flow collected without the lifecycle, a listener not removed |
| Content under the system bars | window insets (edge to edge is standard on new Android versions) |
| Works in debug, fails in release | R8 removed code reached by reflection: add a narrow keep rule |
| Install fails after raising `targetSdk` | `android:exported` missing on a component with an intent filter |
