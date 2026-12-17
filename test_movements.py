def test_income_increases_quantity(client, product):
    response = client.post("/movements", json={"product_id": product["id"], "kind": "in", "quantity": 5})
    assert response.status_code == 201
    assert client.get(f"/products/{product['id']}").json()["quantity"] == 15


def test_outcome_decreases_quantity(client, product):
    client.post("/movements", json={"product_id": product["id"], "kind": "out", "quantity": 4})
    assert client.get(f"/products/{product['id']}").json()["quantity"] == 6


def test_cannot_go_below_zero(client, product):
    response = client.post("/movements", json={"product_id": product["id"], "kind": "out", "quantity": 11})
    assert response.status_code == 409
    assert client.get(f"/products/{product['id']}").json()["quantity"] == 10


def test_movement_for_unknown_product(client):
    response = client.post("/movements", json={"product_id": 999, "kind": "in", "quantity": 1})
    assert response.status_code == 404


def test_list_movements_by_product(client, product):
    client.post("/movements", json={"product_id": product["id"], "kind": "in", "quantity": 2, "comment": "Поставка"})
    client.post("/movements", json={"product_id": product["id"], "kind": "out", "quantity": 1})
    movements = client.get("/movements", params={"product_id": product["id"]}).json()
    assert [m["kind"] for m in movements] == ["out", "in"]
