# Kotlin

Sources: [Kotlin coding conventions](https://kotlinlang.org/docs/coding-conventions.html), [Android Kotlin style guide](https://developer.android.com/kotlin/style-guide) (use it for Android projects).

## Layout

- 4 spaces, no tabs; 100 columns (Android). K&R braces. No semicolons.
- Braces for `if`, `for`, `when` branches and `while`, except a one-line `if`/`when` with at most one `else`.
- One top-level class: file named after it. Several declarations: a descriptive PascalCase name, not `Util`.

## Naming

| Thing | Style |
|---|---|
| package | `lowercase`, no underscores |
| class, object, interface | `PascalCase` |
| function, property, local | `camelCase` |
| `const`, deeply immutable top-level or object `val` | `UPPER_SNAKE_CASE` |
| backing property | `_items` behind `items` |
| `@Composable` returning `Unit` | `PascalCase` |
| acronyms | `IOStream`, `XmlParser` |

No `m` or `s_` prefixes. Tests may use backtick names.

## Imports and documentation

- No wildcard imports; one ASCII-sorted block.
- KDoc on public and protected API unless obvious or an override. Prefer prose to repetitive `@param`/`@return`.

## Idioms

- `val` over `var`; read-only collection types in APIs.
- Avoid `!!`; use `?.`, `?:`, `requireNotNull`.
- `data class` for values, `sealed` types for closed sets with an exhaustive `when`.
- `require` for arguments, `check` for state. Catch specific exceptions; in coroutines rethrow `CancellationException`.
- Close resources with `use { }`. Use structured concurrency, not `GlobalScope`.
- Library code declares visibility and return types explicitly.

## Example

```kotlin
package com.example.orders

import java.math.BigDecimal

private val TAX_RATE = BigDecimal("0.18")

/** One order line. */
data class Item(
    val price: BigDecimal,
    val quantity: Int,
)

/** Returns the total of [items] including tax. */
fun totalWithTax(items: List<Item>): BigDecimal {
    require(items.isNotEmpty()) { "cannot total an order without items" }
    val subtotal = items.sumOf { it.price * it.quantity.toBigDecimal() }
    return subtotal * (BigDecimal.ONE + TAX_RATE)
}
```

## Tool config (`.editorconfig`)

```ini
[*.{kt,kts}]
indent_style = space
indent_size = 4
max_line_length = 100
ktlint_code_style = ktlint_official
ij_kotlin_allow_trailing_comma = true
ij_kotlin_allow_trailing_comma_on_call_site = true
```

Android projects set `ktlint_code_style = android_studio`.

```bash
ktlint "src/**/*.kt"
ktlint --format "src/**/*.kt"
```

Add detekt for complexity and bug patterns, and enable `explicitApi()` in libraries.
