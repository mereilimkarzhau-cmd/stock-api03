from typing import Literal, Optional

from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    sku: str = Field(..., min_length=1, max_length=64, examples=["TSHIRT-BLK-M"])
    name: str = Field(..., min_length=1, max_length=200, examples=["Футболка чёрная, M"])
    price: float = Field(..., ge=0, examples=[4990])
    min_quantity: int = Field(0, ge=0, description="Минимальный остаток для уведомления")


class ProductCreate(ProductBase):
    quantity: int = Field(0, ge=0)


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    price: Optional[float] = Field(None, ge=0)
    min_quantity: Optional[int] = Field(None, ge=0)


class Product(ProductBase):
    id: int
    quantity: int
    created_at: str


class MovementCreate(BaseModel):
    product_id: int
    kind: Literal["in", "out"] = Field(..., description="in — приход, out — расход")
    quantity: int = Field(..., gt=0)
    comment: Optional[str] = Field(None, max_length=500, examples=["Поставка от 01.12"])


class Movement(MovementCreate):
    id: int
    created_at: str


class LowStockItem(BaseModel):
    id: int
    sku: str
    name: str
    quantity: int
    min_quantity: int
    shortage: int = Field(..., description="Сколько не хватает до минимального остатка")


class InventorySummary(BaseModel):
    products: int
    total_units: int
    total_value: float
    low_stock_count: int
