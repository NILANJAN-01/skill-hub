from decimal import Decimal, ROUND_HALF_UP


def to_cents(amount):
    """'12.34' -> 1234"""
    return int((Decimal(str(amount)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def from_cents(cents):
    return "%d.%02d" % divmod(cents, 100)
