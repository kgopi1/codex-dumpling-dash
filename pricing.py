"""Order pricing for Dumpling Dash.

Takes the lines in a customer's cart and works out what they pay.
"""
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

import config

DISCOUNT_THRESHOLD = 100
DISCOUNT_RATE = 0.15
CENT = Decimal("0.01")


def item_price(item, today=None):
    """Price of a single menu item, after any daily specials."""
    today = today or date.today()
    price = item["price"]

    # Dumpling Tuesday: $2 off every potsticker
    if "potsticker" in item["tags"] and today.weekday() == "Tuesday":
        price = price - 2

    return price


def quote_order(lines, menu, today=None):
    """Work out subtotal, discount, tax and total for a list of cart lines.

    lines: [{"id": "pork-potstickers", "qty": 2}, ...]
    menu:  {"pork-potstickers": {...menu item...}, ...}
    """
    subtotal = Decimal("0")
    for line in lines:
        item = menu[line["id"]]
        subtotal += Decimal(str(item_price(item, today))) * line["qty"]

    discount = Decimal("0")
    if subtotal >= DISCOUNT_THRESHOLD:
        discount = subtotal * Decimal(str(DISCOUNT_RATE))

    discount = discount.quantize(CENT, rounding=ROUND_HALF_UP)
    subtotal = subtotal.quantize(CENT, rounding=ROUND_HALF_UP)
    tax = ((subtotal - discount) * Decimal(str(config.TAX_RATE))).quantize(
        CENT, rounding=ROUND_HALF_UP
    )
    total = subtotal - discount + tax

    return {
        "subtotal": float(subtotal),
        "discount": float(discount),
        "tax": float(tax),
        "total": float(total.quantize(CENT, rounding=ROUND_HALF_UP)),
    }
