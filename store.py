"""Menu and order storage. Plain JSON files in data/ -- the truck doesn't need a database."""
import json
import os
import tempfile
import threading
import time
from pathlib import Path

from pricing import quote_order as price_order

DATA_DIR = Path(__file__).parent / "data"
MENU_FILE = DATA_DIR / "menu.json"
ORDERS_FILE = DATA_DIR / "orders.json"
_orders_lock = threading.Lock()


def load_menu():
    """Return the menu as a dict keyed by item id."""
    with open(MENU_FILE, encoding="utf-8") as f:
        items = json.load(f)
    return {item["id"]: item for item in items}


def _load_orders():
    if not ORDERS_FILE.exists():
        return {}
    with open(ORDERS_FILE, encoding="utf-8") as f:
        return json.load(f)


def _save_orders(orders):
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=ORDERS_FILE.parent, delete=False
        ) as f:
            temp_path = Path(f.name)
            json.dump(orders, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp_path, ORDERS_FILE)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()


def quote_order(lines, menu=None):
    """Validate quantities and price a cart using the shared server rules."""
    for line in lines:
        qty = line.get("qty") if isinstance(line, dict) else None
        if type(qty) is not int or not 1 <= qty <= 50:
            raise ValueError("Quantity must be a whole number from 1 to 50.")

    return price_order(lines, menu if menu is not None else load_menu())


def place_order(customer, lines):
    """Validate a cart, price it, and save it for the kitchen."""
    menu = load_menu()

    for line in lines:
        item = menu.get(line["id"])
        if item is None:
            raise ValueError(f"We don't have anything called {line['id']}")
        if item.get("available") is False:
            raise ValueError(f"Sorry, {item['name']} is sold out")

    quote = quote_order(lines, menu)

    with _orders_lock:
        orders = _load_orders()
        existing_numbers = [
            int(order_id[3:])
            for order_id in orders
            if order_id.startswith("DD-")
            and order_id[3:].isdigit()
            and len(order_id[3:]) <= 6
        ]
        order_number = max([1000, *existing_numbers]) + 1
        order_id = f"DD-{order_number}"
        order = {
            "id": order_id,
            "customer": customer,
            "items": [
                {"id": line["id"], "name": menu[line["id"]]["name"], "qty": line["qty"]}
                for line in lines
            ],
            **quote,
            "placed_at": time.strftime("%H:%M:%S"),
            "status": "new",
        }
        orders[order_id] = order
        _save_orders(orders)
    return order


def get_order(order_id):
    return _load_orders().get(order_id)


def all_orders():
    """Newest first, for the kitchen screen."""
    return sorted(_load_orders().values(), key=lambda o: o["id"], reverse=True)
