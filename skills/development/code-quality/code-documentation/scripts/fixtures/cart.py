"""Shopping cart totals."""


class Cart:
    """Items a customer is about to buy. Not thread-safe."""

    def __init__(self):
        self.items = []

    def total(self, tax_rate, rounding=2):
        """Return the price of all items with tax.

        Args:
            tax_rate (float): tax as a fraction, for example 0.18.
            currency: left over from an older version.
        """
        return round(sum(self.items) * (1 + tax_rate), rounding)

    def add_item(self, price):
        """Add item."""
        self.items.append(price)

    def clear(self):
        self.items = []

    def _audit(self):
        pass


def apply_discount(cart, percent):
    """Lower every price in the cart.

    :param cart: cart to change in place.
    :param percent: 0 to 100.
    """

    def helper(value):
        return value * (100 - percent) / 100

    cart.items = [helper(v) for v in cart.items]
