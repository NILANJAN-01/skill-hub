import unittest

from vouchers.codes import check


class CheckTests(unittest.TestCase):
    def test_reasons(self):
        self.assertIsNone(check("AAAAAAAA"))
        self.assertEqual(check("AAA"), "length")
        self.assertEqual(check("AAAAAAA1"), "character")
        self.assertEqual(check("AAAAAAAB"), "checksum")
