# Python

Sources: [PEP 8](https://peps.python.org/pep-0008/) (style), [PEP 257](https://peps.python.org/pep-0257/) (docstrings), [typing docs](https://typing.python.org/).

## Layout

- 4 spaces, no tabs. PEP 8 sets 79 columns (comments and docstrings 72) and lets a team use up to 99 for code. The config below uses ruff's default, 88.
- Two blank lines around top-level definitions, one between methods.

## Naming

| Thing | Style |
|---|---|
| module, package | `short_lowercase` |
| class, exception | `CapWords`; errors end in `Error` |
| function, variable, argument | `snake_case` |
| constant | `UPPER_SNAKE_CASE` |
| non-public | `_leading_underscore` |

Avoid `l`, `O`, `I` as names.

## Imports

Top of file, after the module docstring. Groups: standard library, third party, local, separated by a blank line. Absolute imports preferred. No `from x import *`.

## Docstrings and types

- Public modules, classes, functions and methods have `"""` docstrings. First line is an imperative summary ending in a period ("Return ..."); a blank line before details.
- Type-hint public signatures. Use `X | None`, built-in generics (`list[str]`).

## Errors and idioms

- Catch specific exceptions; no bare `except:`. Chain with `raise NewError(...) from err`.
- Keep `try` blocks small. Use `with` for files, locks and connections.
- Compare with `is None`; test types with `isinstance`.
- No mutable default arguments. Use `logging`, not `print`, in libraries.

## Example

```python
"""Order totals."""

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal

TAX_RATE = Decimal("0.18")


class EmptyOrderError(ValueError):
    """Raised when an order has no items."""


@dataclass(frozen=True)
class Item:
    """One order line."""

    price: Decimal
    quantity: int


def total_with_tax(items: Iterable[Item]) -> Decimal:
    """Return the order total including tax."""
    lines = list(items)
    if not lines:
        raise EmptyOrderError("cannot total an order without items")
    subtotal = sum((item.price * item.quantity for item in lines), Decimal(0))
    return subtotal * (1 + TAX_RATE)
```

## Tool config (`pyproject.toml`)

```toml
[tool.ruff]
line-length = 88

[tool.ruff.lint]
select = ["E", "W", "F", "I", "N", "UP", "B", "SIM", "D", "S"]

[tool.ruff.lint.pydocstyle]
convention = "pep257"

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["D", "S101"]

[tool.mypy]
strict = true
```

```bash
ruff format .
ruff check .
mypy .
```
