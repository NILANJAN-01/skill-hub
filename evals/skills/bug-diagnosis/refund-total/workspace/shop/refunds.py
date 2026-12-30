from shop.money import from_cents, to_cents


def balance_after_refund(paid, refunded):
    """What the customer still has paid, after a refund."""
    return from_cents(to_cents(paid) - to_cents(refunded))
