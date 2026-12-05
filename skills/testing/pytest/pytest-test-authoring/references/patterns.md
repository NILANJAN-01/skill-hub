# Pytest patterns (checked with pytest 9.2)

## Strict configuration (`pyproject.toml`)

```toml
[tool.pytest]
minversion = "9.0"
testpaths = ["tests"]
pythonpath = ["src"]
addopts = ["--strict-markers", "--strict-config"]
markers = ["slow: takes more than a second"]
xfail_strict = true
```

For pytest 8 and older use `[tool.pytest.ini_options]`, where `addopts` may be a string.

## Fixtures, parametrize and isolation

```python
import pytest

from shop.cart import total


@pytest.fixture
def prices():
    return [10.0, 5.5]


@pytest.mark.parametrize(("tax", "expected"), [(0.1, 17.05), (0.2, 18.6)], ids=["ten", "twenty"])
def test_sum_with_tax(prices, tax, expected):
    assert total(prices, tax) == pytest.approx(expected)


def test_negative_tax_is_rejected():
    with pytest.raises(ValueError, match="negative"):
        total([1], tax=-1)


@pytest.fixture
def receipt(tmp_path):
    path = tmp_path / "receipt.txt"
    yield path
    path.unlink(missing_ok=True)  # cleanup after the test


def test_receipt_is_written(receipt, monkeypatch):
    monkeypatch.setenv("CURRENCY", "EUR")  # undone after the test
    receipt.write_text("15.50", encoding="utf-8")
    assert receipt.read_text(encoding="utf-8") == "15.50"
```

## Layout

```
pyproject.toml
src/shop/...
tests/
  conftest.py          shared fixtures
  unit/test_cart.py
  integration/...      slower tests, marked
```
