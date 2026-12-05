# Doc comment formats

Use the project's existing style first. These are the defaults when it has none.

## Python (PEP 257, Google style)

```python
class RateLimiter:
    """Allows at most `limit` calls in any `window` seconds. Not thread-safe."""

    def acquire(self, key: str, now: float) -> bool:
        """Record a call for key and say whether it is allowed.

        Args:
            key: caller being limited, for example a user id.
            now: current time in seconds; must not go backwards.

        Returns:
            False when the limit is reached; the call is then not recorded.

        Raises:
            ValueError: if key is empty.
        """
```

## Kotlin (KDoc)

```kotlin
/**
 * Allows at most [limit] calls in any [windowMillis]. Not thread-safe.
 *
 * @property limit calls allowed per window, at least 1.
 */
class RateLimiter(val limit: Int, private val windowMillis: Long) {
    /**
     * Records a call for [key] and says whether it is allowed.
     *
     * @param key caller being limited, for example a user id.
     * @param nowMillis current time; must not go backwards.
     * @return false when the limit is reached; the call is then not recorded.
     * @throws IllegalArgumentException if [key] is empty.
     */
    fun acquire(key: String, nowMillis: Long): Boolean
}
```

## Java (Javadoc)

```java
/**
 * Records a call for {@code key} and says whether it is allowed.
 *
 * @param key caller being limited, for example a user id
 * @param nowMillis current time; must not go backwards
 * @return false when the limit is reached; the call is then not recorded
 * @throws IllegalArgumentException if {@code key} is empty
 */
public boolean acquire(String key, long nowMillis) { ... }
```

## TypeScript and JavaScript (TSDoc / JSDoc)

```ts
/**
 * Records a call for `key` and says whether it is allowed.
 *
 * @param key - caller being limited, for example a user id
 * @param nowMillis - current time; must not go backwards
 * @returns false when the limit is reached; the call is then not recorded
 * @throws RangeError if `key` is empty
 */
export function acquire(key: string, nowMillis: number): boolean;
```

In TypeScript, do not repeat types in the comment. In plain JavaScript, add them: `@param {string} key`.

## What to say, by item

| Item | Say |
|---|---|
| Module or file | What lives here and when to use it; one paragraph |
| Class | What one instance represents, its limits (thread safety, lifetime) |
| Function | Behaviour seen by the caller, meaning and units of inputs, result, side effects, errors |
| Field | What the value means, units, bounds, what empty or null means |
| Block inside a function | Why it is there, only when the code cannot show it |
