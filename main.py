from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.routers import products, movements, reports, export


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Stock API",
    description="REST API для учёта товаров на складе малого бизнеса",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(products.router)
app.include_router(movements.router)
app.include_router(reports.router)
app.include_router(export.router)


@app.get("/health", tags=["system"])
def health() -> dict:
    return {"status": "ok"}
