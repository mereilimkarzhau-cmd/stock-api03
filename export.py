import csv
import io
import sqlite3

from fastapi import APIRouter, Depends, Response

from app.database import get_db

router = APIRouter(prefix="/export", tags=["export"])

CSV_HEADER = ["SKU", "Название", "Цена", "Остаток", "Мин. остаток", "Стоимость остатка"]


@router.get("/products.csv")
def export_products_csv(db: sqlite3.Connection = Depends(get_db)) -> Response:
    """Выгрузка остатков в CSV (открывается в Excel / Google Таблицах)."""
    rows = db.execute(
        "SELECT sku, name, price, quantity, min_quantity FROM products ORDER BY name"
    ).fetchall()

    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";")
    writer.writerow(CSV_HEADER)
    for r in rows:
        writer.writerow([
            r["sku"],
            r["name"],
            f"{r['price']:.2f}",
            r["quantity"],
            r["min_quantity"],
            f"{r['price'] * r['quantity']:.2f}",
        ])

    # BOM нужен, чтобы Excel корректно показал кириллицу
    return Response(
        content="\ufeff" + buffer.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="products.csv"'},
    )
