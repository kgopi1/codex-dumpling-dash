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

    order = store.place_order("Guest", [{"id": "pork-potstickers", "qty": 2}])

    assert order["items"][0]["qty"] == 2
    assert order["subtotal"] == 19.0
    assert orders_file.exists()
