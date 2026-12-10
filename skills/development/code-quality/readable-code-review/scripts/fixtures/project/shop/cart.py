"""Shopping cart used by the fixtures of test_review_check.py. Every problem here is on purpose."""

TAX_RATE = 0.19


class Cart:
    """Items a customer intends to buy, with their prices in cents."""

    def __init__(self):
        self.prices = []

    def total(self, include_tax=False):
        subtotal = sum(self.prices)
        if subtotal > 5000:
            subtotal -= 250
        if include_tax:
            return round(subtotal * (1 + TAX_RATE))
        return subtotal

    def add(self, price):
        """Add.

        Args:
            price: price in cents.
            quantity: how many.
        """
        # add price to prices
        self.prices.append(price)


def process(data, tmp):
    """Return the cart prices above a floor, sorted from cheapest."""
    return sorted(p for p in data.prices if p > tmp)


def classify(cart):
    """Name a size class for a cart, from its item count and total."""
    if cart.prices:
        for price in cart.prices:
            if price > 0:
                while price > 10:
                    if price % 2:
                        price -= 3
                    else:
                        price //= 2
    if len(cart.prices) > 3:
        return "large"
    elif len(cart.prices) > 1:
        return "medium"
    return "small"


def apply_coupon(cart, code, percent, limit, stack, region, currency):
    """Lower every price by percent, at most limit cents each, for a known coupon code."""
    if code not in ("WELCOME", "SPRING"):
        return cart
    cart.prices = [p - min(limit, p * percent // 100) for p in cart.prices]
    return cart
