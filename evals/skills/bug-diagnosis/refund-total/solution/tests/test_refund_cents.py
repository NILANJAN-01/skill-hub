import unittest

from shop.refunds import balance_after_refund


class RefundCents(unittest.TestCase):
    def test_reported_case(self):
        self.assertEqual(balance_after_refund("59.97", "19.99"), "39.98")
