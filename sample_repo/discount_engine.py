"""
Discount Engine - Sample E-Commerce Repository
Contains duplicated discount calculation logic across customer tiers.
"""
from typing import Dict, List

class DiscountEngine:
    def __init__(self):
        pass

    def calculate_regular_discount(self, order_total: float, coupon_code: str = "") -> float:
        """Calculate discount for regular customers."""
        discount = 0.0
        # Smell: Duplicated threshold checks
        if order_total >= 100.0:
            discount += order_total * 0.05
        elif order_total >= 50.0:
            discount += order_total * 0.02
            
        if coupon_code == "SAVE10":
            discount += 10.0
        elif coupon_code == "SUMMER":
            discount += order_total * 0.10
            
        # Hard cap
        if discount > order_total * 0.5:
            discount = order_total * 0.5
        return round(discount, 2)

    def calculate_vip_discount(self, order_total: float, coupon_code: str = "") -> float:
        """Calculate discount for VIP customers - copy-pasted with slight tweaks."""
        discount = 0.0
        # Smell: Copy-pasted logic with modified base rate
        if order_total >= 100.0:
            discount += order_total * 0.15
        elif order_total >= 50.0:
            discount += order_total * 0.08
            
        if coupon_code == "SAVE10":
            discount += 15.0  # Slightly better for VIP
        elif coupon_code == "SUMMER":
            discount += order_total * 0.15
            
        # Hard cap
        if discount > order_total * 0.6:
            discount = order_total * 0.6
        return round(discount, 2)

    def calculate_wholesale_discount(self, order_total: float, coupon_code: str = "") -> float:
        """Calculate discount for wholesale customers - another copy-paste iteration."""
        discount = 0.0
        if order_total >= 1000.0:
            discount += order_total * 0.25
        elif order_total >= 500.0:
            discount += order_total * 0.20
            
        if coupon_code == "BULK":
            discount += 50.0
            
        if discount > order_total * 0.4:
            discount = order_total * 0.4
        return round(discount, 2)
