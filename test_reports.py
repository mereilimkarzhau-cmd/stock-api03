def test_low_stock_report(client, product):
    client.post("/movements", json={"product_id": product["id"], "kind": "out", "quantity": 8})
    report = client.get("/reports/low-stock").json()
    assert len(report) == 1
    assert report[0]["sku"] == "MUG-01"
    assert report[0]["shortage"] == 1


def test_summary(client, product):
    client.post("/products", json={"sku": "TEA-01", "name": "Чай", "price": 500, "quantity": 4})
    summary = client.get("/reports/summary").json()
    assert summary == {
        "products": 2,
        "total_units": 14,
        "total_value": 17000.0,
        "low_stock_count": 0,
    }
