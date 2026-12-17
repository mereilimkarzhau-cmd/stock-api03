def test_export_csv(client, product):
    response = client.get("/export/products.csv")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    lines = response.text.lstrip("\ufeff").strip().splitlines()
    assert lines[0].startswith("SKU;Название")
    assert lines[1] == "MUG-01;Кружка;1500.00;10;3;15000.00"
