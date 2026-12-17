import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.database import get_db
from app.schemas import Product, ProductCreate, ProductUpdate

router = APIRouter(prefix="/products", tags=["products"])


def get_product_or_404(db: sqlite3.Connection, product_id: int) -> sqlite3.Row:
    row = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return row


@router.get("", response_model=list[Product])
def list_products(
    search: str | None = Query(None, description="Поиск по названию или артикулу"),
    db: sqlite3.Connection = Depends(get_db),
):
    if search:
        pattern = f"%{search}%"
        rows = db.execute(
            "SELECT * FROM products WHERE name LIKE ? OR sku LIKE ? ORDER BY name",
            (pattern, pattern),
        ).fetchall()
    else:
        rows = db.execute("SELECT * FROM products ORDER BY name").fetchall()
    return [dict(r) for r in rows]


@router.post("", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, db: sqlite3.Connection = Depends(get_db)):
    try:
        cur = db.execute(
            "INSERT INTO products (sku, name, price, quantity, min_quantity) VALUES (?, ?, ?, ?, ?)",
            (payload.sku, payload.name, payload.price, payload.quantity, payload.min_quantity),
        )
        db.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product with this SKU already exists",
        )
    return dict(get_product_or_404(db, cur.lastrowid))


@router.get("/{product_id}", response_model=Product)
def get_product(product_id: int, db: sqlite3.Connection = Depends(get_db)):
    return dict(get_product_or_404(db, product_id))


@router.patch("/{product_id}", response_model=Product)
def update_product(product_id: int, payload: ProductUpdate, db: sqlite3.Connection = Depends(get_db)):
    get_product_or_404(db, product_id)
    changes = payload.model_dump(exclude_unset=True, exclude_none=True)
    if changes:
        columns = ", ".join(f"{key} = ?" for key in changes)
        db.execute(f"UPDATE products SET {columns} WHERE id = ?", (*changes.values(), product_id))
        db.commit()
    return dict(get_product_or_404(db, product_id))


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, db: sqlite3.Connection = Depends(get_db)):
    get_product_or_404(db, product_id)
    db.execute("DELETE FROM products WHERE id = ?", (product_id,))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
