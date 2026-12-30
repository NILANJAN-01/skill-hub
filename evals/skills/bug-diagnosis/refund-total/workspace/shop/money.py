def to_cents(amount):
    """'12.34' -> 1234"""
    return int(float(amount) * 100)


def from_cents(cents):
    return "%d.%02d" % divmod(cents, 100)
