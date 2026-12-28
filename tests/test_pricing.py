import pytest

from pricing import quote_order

MENU = {
    "pork-potstickers": {"id": "pork-potstickers", "price": 9.5, "tags": ["potsticker", "pork"]},
    "scallion-pancake": {"id": "scallion-pancake", "price": 6.75, "tags": ["side"]},
    "just-under-threshold": {"id": "just-under-threshold", "price": 99.99, "tags": []},
    "at-threshold": {"id": "at-threshold", "price": 100.00, "tags": []},
    "just-over-threshold": {"id": "just-over-threshold", "price": 100.01, "tags": []},
}


def test_small_order_has_no_discount():
    quote = quote_order([{"id": "scallion-pancake", "qty": 2}], MENU)
    assert quote["discount"] == 0
    assert quote["subtotal"] == 13.5


def test_big_order_gets_discount():
    # 12 x $9.50 = $114, 15% off = $17.10
    quote = quote_order([{"id": "pork-potstickers", "qty": 12}], MENU)
    assert quote["discount"] == 17.1


def test_dana_order_tax_and_total():
    quote = quote_order([{"id": "pork-potstickers", "qty": 12}], MENU)
    assert quote["tax"] == 9.21
    assert quote["total"] == 106.11


def test_order_just_under_100_has_no_discount():
    quote = quote_order([{"id": "just-under-threshold", "qty": 1}], MENU)
    assert quote["discount"] == 0


def test_order_of_exactly_100_gets_discount():
    quote = quote_order([{"id": "at-threshold", "qty": 1}], MENU)
    assert quote["discount"] == 15.00
    assert quote["total"] == 93.08


def test_order_just_over_100_gets_15_percent_discount():
    quote = quote_order([{"id": "just-over-threshold", "qty": 1}], MENU)
    assert quote["discount"] == 15.00
