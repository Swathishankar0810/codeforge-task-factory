"""
Payment Gateway Service - Sample E-Commerce Repository
Contains currency conversion, payment execution, and fee calculation.
"""
from typing import Dict, Optional

EXCHANGE_RATES = {
    ("USD", "EUR"): 0.85,
    ("EUR", "USD"): 1.18,
    ("USD", "GBP"): 0.73,
    ("GBP", "USD"): 1.37,
    ("USD", "JPY"): 110.0,
    ("JPY", "USD"): 0.0091,
}

class PaymentGateway:
    def __init__(self, fee_percentage: float = 0.02):
        self.fee_percentage = fee_percentage
        self.processed_transactions = []

    def convert_currency(self, amount: float, from_curr: str, to_curr: str) -> float:
        """
        Convert amount from one currency to another using exchange rates.
        
        SMELL / BUG:
        1. Does not check for negative or zero amounts properly.
        2. Float rounding errors: e.g. 19.99 * 0.85 can yield 16.9915 instead of standard 2-decimal rounding.
        3. Fails to handle JPY zero-decimal currency standard.
        4. When from_curr == to_curr, does not return amount immediately.
        5. Missing rate throws generic KeyError rather than custom CurrencyError.
        """
        if from_curr == to_curr:
            return amount
            
        rate = EXCHANGE_RATES.get((from_curr, to_curr))
        if rate is None:
            # Bug: raw KeyError instead of clean validation
            raise ValueError(f"Exchange rate not found for {from_curr} to {to_curr}")
            
        # Bug: Float precision issue, no rounding to 2 decimal places (or 0 for JPY)
        converted = amount * rate
        return converted

    def calculate_processing_fee(self, amount: float, min_fee: float = 0.50) -> float:
        """Calculate gateway fee with a minimum threshold."""
        fee = amount * self.fee_percentage
        if fee < min_fee:
            return min_fee
        return round(fee, 2)

    def process_charge(self, user_id: str, amount: float, currency: str) -> Dict[str, any]:
        """Process a customer payment charge."""
        if amount <= 0:
            raise ValueError("Charge amount must be positive")
            
        fee = self.calculate_processing_fee(amount)
        net_amount = round(amount - fee, 2)
        
        tx = {
            "tx_id": f"tx_{len(self.processed_transactions) + 1000}",
            "user_id": user_id,
            "gross": amount,
            "fee": fee,
            "net": net_amount,
            "currency": currency,
            "status": "SETTLED"
        }
        self.processed_transactions.append(tx)
        return tx
