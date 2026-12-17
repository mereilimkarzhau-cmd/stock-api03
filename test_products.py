def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_and_get_product(client, product):
    response = client.get(f"/products/{product['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == "Кружка"
    assert response.json()["quantity"] == 10


def test_duplicate_sku_returns_409(client, product):
    response = client.post("/products", json={"sku": "MUG-01", "name": "Другая", "price": 1})
    assert response.status_code == 409


def test_negative_price_rejected(client):
    response = client.post("/products", json={"sku": "X", "name": "X", "price": -5})
    assert response.status_code == 422


def test_search_products(client, product):
    client.post("/products", json={"sku": "TEA-01", "name": "Чай зелёный", "price": 900})
    names = [p["name"] for p in client.get("/products", params={"search": "Чай"}).json()]
    assert names == ["Чай зелёный"]


def test_update_product(client, product):
    response = client.patch(f"/products/{product['id']}", json={"price": 1700})
    assert response.status_code == 200
    assert response.json()["price"] == 1700
    assert response.json()["name"] == "Кружка"


def test_delete_product(client, product):
    assert client.delete(f"/products/{product['id']}").status_code == 204
    assert client.get(f"/products/{product['id']}").status_code == 404
