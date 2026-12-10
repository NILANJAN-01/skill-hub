"""Test file of the fixture project: counted as a caller, never reviewed."""

from shop.cart import Cart


def test_total_is_zero_for_empty_cart():
    assert Cart().total() == 0
