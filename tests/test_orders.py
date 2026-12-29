import pytest

import store


@pytest.mark.parametrize(
    "line",
    [
        {"id": "pork-potstickers", "qty": -3},
        {"id": "pork-potstickers", "qty": 0},
        {"id": "pork-potstickers", "qty": 1.5},
        {"id": "pork-potstickers", "qty": "three"},
        {"id": "pork-potstickers", "qty": True},
        {"id": "pork-potstickers", "qty": False},
        {"id": "pork-potstickers"},
        {"id": "pork-potstickers", "qty": 51},
    ],
)
def test_place_order_rejects_invalid_quantities(tmp_path, monkeypatch, line):
    orders_file = tmp_path / "orders.json"
    monkeypatch.setattr(store, "ORDERS_FILE", orders_file)

    with pytest.raises(ValueError, match="Quantity must be a whole number from 1 to 50"):
        store.place_order("Guest", [line])

    with pytest.raises(ValueError, match="Quantity must be a whole number from 1 to 50"):
        store.quote_order([line])

    assert not orders_file.exists()


def test_normal_order_still_works(tmp_path, monkeypatch):
    orders_file = tmp_path / "orders.json"
    monkeypatch.setattr(store, "ORDERS_FILE", orders_file)

    order = store.place_order("Guest", [{"id": "scallion-pancake", "qty": 2}])

    assert order["items"][0]["qty"] == 2
    assert order["subtotal"] == 13.5
    assert orders_file.exists()


def test_threaded_orders_get_unique_ids_and_all_reach_storage(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    orders_file = tmp_path / "orders.json"
    monkeypatch.setattr(store, "ORDERS_FILE", orders_file)
    start_together = Barrier(20)

    def place_one(index):
        start_together.wait()
        return store.place_order(
            f"Guest {index}", [{"id": "pork-potstickers", "qty": 1}]
        )

    with ThreadPoolExecutor(max_workers=20) as pool:
        placed = list(pool.map(place_one, range(20)))

    saved = store.all_orders()
    order_numbers = [order["id"] for order in placed]
    assert len(set(order_numbers)) == 20
    assert len(saved) == 20
    assert {order["id"] for order in saved} == set(order_numbers)
    assert all(order_number.startswith("DD-") for order_number in order_numbers)
