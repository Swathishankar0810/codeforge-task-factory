"""
Baseline test suite for Payment Gateway.
Compatible with both pytest and python -m unittest.
"""
import unittest
from payment_gateway import PaymentGateway

class TestPaymentGateway(unittest.TestCase):
    def test_happy_path_charge(self):
        gateway = PaymentGateway()
        tx = gateway.process_charge("user_123", 100.0, "USD")
        self.assertEqual(tx["status"], "SETTLED")
        self.assertEqual(tx["gross"], 100.0)
        self.assertEqual(tx["fee"], 2.0)
        self.assertEqual(tx["net"], 98.0)

if __name__ == "__main__":
    unittest.main()
