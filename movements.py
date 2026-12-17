import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.database import get_db
from app.schemas import Movement, MovementCreate

router = APIRouter(prefix="/movements", tags=["movements"])


@router.post("", response_model=Movement, status_code=status.HTTP_201_CREATED)
def create_movement(payload: MovementCreate, db: sqlite3.Connection = Depends(get_db)):
    """Приход или расход товара. Остаток пересчитывается автоматически."""
    product = db.execute(
        "SELECT quantity FROM products WHERE id = ?", (payload.product_id,)
    ).fetchone()
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    delta = payload.quantity if payload.kind == "in" else -payload.quantity
    new_quantity = product["quantity"] + delta
    if new_quantity < 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Not enough stock: available {product['quantity']}, requested {payload.quantity}",
        )

    db.execute("UPDATE products SET quantity = ? WHERE id = ?", (new_quantity, payload.product_id))
    cur = db.execute(
        "INSERT INTO movements (product_id, kind, quantity, comment) VALUES (?, ?, ?, ?)",
        (payload.product_id, payload.kind, payload.quantity, payload.comment),
    )
    db.commit()
    row = db.execute("SELECT * FROM movements WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


@router.get("", response_model=list[Movement])
def list_movements(
    product_id: int | None = Query(None, description="Фильтр по товару"),
    limit: int = Query(50, ge=1, le=500),
    db: sqlite3.Connection = Depends(get_db),
):
    if product_id is not None:
        rows = db.execute(
            "SELECT * FROM movements WHERE product_id = ? ORDER BY id DESC LIMIT ?",
            (product_id, limit),
        ).fetchall()
    else:
        rows = db.execute("SELECT * FROM movements ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]
