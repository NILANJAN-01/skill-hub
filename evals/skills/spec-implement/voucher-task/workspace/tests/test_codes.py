import unittest

from vouchers.codes import is_valid


class CodeTests(unittest.TestCase):
    def test_short_code(self):
        self.assertFalse(is_valid("ABC"))
