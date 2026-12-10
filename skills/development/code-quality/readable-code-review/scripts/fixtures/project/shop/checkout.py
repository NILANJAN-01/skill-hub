"""Checkout flow: the caller side of the call map fixtures."""

from shop.cart import Cart, apply_coupon


def place_order(prices):
    """Build a cart from prices in cents and return what the customer pays, tax included."""
    cart = Cart()
    for price in prices:
        cart.add(price)
    apply_coupon(cart, "WELCOME", 10, 500, False, "EU", "EUR")
    return cart.total(include_tax=True)


def preview(prices):
    """Return the subtotal in cents, without tax, for showing in the basket."""
    cart = Cart()
    for price in prices:
        cart.add(price)
    return cart.total()
