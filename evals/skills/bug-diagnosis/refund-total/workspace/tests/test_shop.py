import unittest

from shop.invoices import invoice_total
from shop.refunds import balance_after_refund


class ShopTests(unittest.TestCase):
    def test_refund(self):
        self.assertEqual(balance_after_refund("50.00", "10.00"), "40.00")

    def test_invoice(self):
        self.assertEqual(invoice_total(["10.50", "2.25"]), "12.75")
