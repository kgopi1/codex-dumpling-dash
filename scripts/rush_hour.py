#!/usr/bin/env python3
"""Send ten simultaneous orders to the local Dumpling Dash server."""

import json
import threading
import urllib.error
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor


BASE_URL = "http://localhost:8080"
CUSTOMER_COUNT = 10
TIMEOUT_SECONDS = 15


def get_orders():
    request = urllib.request.Request(f"{BASE_URL}/api/orders")
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.loads(response.read().decode("utf-8"))


def place_order(start_gate, customer):
    payload = {
        "customer": customer,
        "lines": [{"id": "pork-potstickers", "qty": 1}],
    }
    request = urllib.request.Request(
        f"{BASE_URL}/api/orders",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        start_gate.wait()
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            result = json.loads(response.read().decode("utf-8"))
            if response.status != 201 or not result.get("id"):
                return None
            return result["id"]
    except (OSError, ValueError, urllib.error.URLError):
        return None


def main():
    run_tag = uuid.uuid4().hex[:8]
    customers = [f"Rush-{run_tag}-{number:02d}" for number in range(1, CUSTOMER_COUNT + 1)]
    start_gate = threading.Barrier(CUSTOMER_COUNT)

    with ThreadPoolExecutor(max_workers=CUSTOMER_COUNT) as pool:
        futures = [pool.submit(place_order, start_gate, customer) for customer in customers]
        order_ids = [future.result() for future in futures]

    errors = sum(order_id is None for order_id in order_ids)
    confirmations = CUSTOMER_COUNT - errors
    distinct_order_numbers = len({order_id for order_id in order_ids if order_id is not None})

    try:
        kitchen_orders = get_orders()
        customers_seen = {order.get("customer") for order in kitchen_orders}
        kitchen_count = sum(customer in customers_seen for customer in customers)
    except (OSError, ValueError, urllib.error.URLError):
        kitchen_count = 0

    print(f"Customer errors: {errors}")
    print(f"Confirmations: {confirmations}")
    print(f"Different order numbers: {distinct_order_numbers}")
    print(f"New orders on kitchen screen: {kitchen_count}")

    passed = (
        errors == 0
        and confirmations == CUSTOMER_COUNT
        and distinct_order_numbers == CUSTOMER_COUNT
        and kitchen_count == CUSTOMER_COUNT
    )
    print("PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
