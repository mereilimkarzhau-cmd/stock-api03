import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DB_PATH", str(tmp_path / "test.db"))
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def product(client):
    response = client.post(
        "/products",
        json={"sku": "MUG-01", "name": "Кружка", "price": 1500, "quantity": 10, "min_quantity": 3},
    )
    assert response.status_code == 201
    return response.json()
