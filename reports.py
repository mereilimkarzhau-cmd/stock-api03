import sqlite3

from fastapi import APIRouter, Depends

from app.database import get_db
from app.schemas import InventorySummary, LowStockItem

router = APIRouter(prefix="/reports", tags=["reports"])

LOW_STOCK_CONDITION = "min_quantity > 0 AND quantity <= min_quantity"


@router.get("/low-stock", response_model=list[LowStockItem])
def low_stock(db: sqlite3.Connection = Depends(get_db)):
    """Товары, которые пора дозаказать."""
    rows = db.execute(
        f"""
        SELECT id, sku, name, quantity, min_quantity, (min_quantity - quantity) AS shortage
        FROM products
        WHERE {LOW_STOCK_CONDITION}
        ORDER BY shortage DESC, name
        """
    ).fetchall()
    return [dict(r) for r in rows]


@router.get("/summary", response_model=InventorySummary)
def summary(db: sqlite3.Connection = Depends(get_db)):
    """Общая сводка по складу: количество позиций, единиц и стоимость."""
    row = db.execute(
        """
        SELECT COUNT(*)                       AS products,
               COALESCE(SUM(quantity), 0)         AS total_units,
               COALESCE(SUM(quantity * price), 0) AS total_value
        FROM products
        """
    ).fetchone()
    low = db.execute(f"SELECT COUNT(*) FROM products WHERE {LOW_STOCK_CONDITION}").fetchone()[0]
    return {
        "products": row["products"],
        "total_units": row["total_units"],
        "total_value": round(row["total_value"], 2),
        "low_stock_count": low,
    }
