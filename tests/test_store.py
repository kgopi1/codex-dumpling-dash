import pytest

import store


def test_place_order_rejects_unavailable_item_without_saving(tmp_path, monkeypatch):
    orders_file = tmp_path / "orders.json"
    monkeypatch.setattr(store, "ORDERS_FILE", orders_file)
    monkeypatch.setattr(
        store,
        "load_menu",
        lambda: {
            "truffle-dumplings": {
                "id": "truffle-dumplings",
                "name": "Truffle Mushroom Dumplings",
                "price": 14.75,
                "tags": ["vegetarian"],
                "available": False,
            }
        },
    )

    with pytest.raises(ValueError, match="Truffle Mushroom Dumplings is sold out"):
        store.place_order("Guest", [{"id": "truffle-dumplings", "qty": 1}])

    assert not orders_file.exists()
