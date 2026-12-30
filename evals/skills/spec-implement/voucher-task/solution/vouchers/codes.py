"""Voucher codes."""
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def check(code):
    """None for a valid code, otherwise "length", "character" or "checksum"."""
    code = code.replace(" ", "").replace("-", "").upper()
    if len(code) != 8:
        return "length"
    if any(c not in ALPHABET for c in code):
        return "character"
    total = sum(i * ALPHABET.index(c) for i, c in enumerate(code[:7], 1))
    return None if code[7] == ALPHABET[total % 32] else "checksum"


def is_valid(code):
    return check(code) is None
