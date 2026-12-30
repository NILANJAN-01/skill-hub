from shop.money import from_cents, to_cents


def invoice_total(prices):
    return from_cents(sum(to_cents(p) for p in prices))
