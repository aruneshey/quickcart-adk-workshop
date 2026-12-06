"""Pretend database.

A real shop would read orders and products from a database.
Keeping the data in its own file means only this file changes when we switch to a real one.
"""

ORDERS = {
    "ORD-1001": {"item": "Wireless earbuds", "status": "shipped", "arrives": "Friday"},
    "ORD-1002": {"item": "Phone case", "status": "delivered"},
    "ORD-1003": {"item": "Smartwatch", "status": "being packed"},
}

PRODUCTS = {
    "wireless earbuds": {"price": 59, "in_stock": True, "about": "8 hours of battery, sweat-resistant."},
    "phone case": {"price": 19, "in_stock": True, "about": "Soft silicone, fits phones up to 6.7 inches."},
    "smartwatch": {"price": 249, "in_stock": False, "about": "Waterproof, tracks heart rate and sleep."},
}
