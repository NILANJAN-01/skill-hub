# Java

Source: [Google Java Style Guide](https://google.github.io/styleguide/javaguide.html).

## Layout

- Indent 2 spaces, continuation at least 4, no tabs; 100 columns.
- Braces on every `if`, `else`, `for`, `do`, `while`; K&R style.
- One top-level class per file, named after it. One variable per declaration. `String[] args`.
- Modifier order: `public protected private abstract default static final sealed non-sealed transient volatile synchronized native strictfp`.

## Naming

| Thing | Style |
|---|---|
| package | `lowercase`, no underscores |
| class, interface, record, enum | `UpperCamelCase` |
| method, field, parameter, local | `lowerCamelCase` |
| constant | `UPPER_SNAKE_CASE` |
| type variable | `T`, `E2` or `RequestT` |

No `mName`, `name_` or `kName`. `long` literals end in `L`.

## Imports and Javadoc

- No wildcard imports. Static imports in one group, others in another, each ASCII-sorted.
- Javadoc on public and protected members of visible classes unless self-explanatory or an override. Start with a short summary fragment; tags in order `@param`, `@return`, `@throws`, `@deprecated`.

## Switch, errors, idioms

- Every `switch` is exhaustive; mark fall-through with `// fall through`; prefer the arrow form.
- Always `@Override` where legal. No `finalize`.
- Never leave a `catch` empty without a comment explaining why. Keep the cause when wrapping.
- try-with-resources for anything closeable.
- Prefer `final` fields, `record` for values, `Optional` as a return type only, interfaces (`List`) over implementations in signatures. No raw types.

## Example

```java
package com.example.orders;

import java.math.BigDecimal;
import java.util.List;

/** Totals for customer orders. */
public final class OrderTotals {
  private static final BigDecimal TAX_RATE = new BigDecimal("0.18");

  private OrderTotals() {}

  /** One order line. */
  public record Item(BigDecimal price, int quantity) {}

  /**
   * Returns the order total including tax.
   *
   * @param items the order lines, at least one
   * @return the total with tax
   * @throws IllegalArgumentException if there are no items
   */
  public static BigDecimal totalWithTax(List<Item> items) {
    if (items.isEmpty()) {
      throw new IllegalArgumentException("cannot total an order without items");
    }
    BigDecimal subtotal =
        items.stream()
            .map(item -> item.price().multiply(BigDecimal.valueOf(item.quantity())))
            .reduce(BigDecimal.ZERO, BigDecimal::add);
    return subtotal.multiply(BigDecimal.ONE.add(TAX_RATE));
  }
}
```

## Tools

Let [google-java-format](https://github.com/google/google-java-format) own layout, and run Checkstyle with its bundled `google_checks.xml`.

```bash
java -jar google-java-format.jar --set-exit-if-changed --dry-run src/main/java/com/example/orders/OrderTotals.java
java -jar checkstyle-all.jar -c /google_checks.xml src/main/java
```

In a build, prefer the Spotless plugin (formatting) with the Checkstyle plugin, and add Error Prone or SpotBugs for bug patterns.
