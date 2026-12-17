# 📦 Stock API

![CI](../../actions/workflows/ci.yml/badge.svg)

REST API для учёта товаров на складе небольшого магазина или интернет-магазина.
Помогает вести остатки, фиксировать приход и расход и вовремя дозаказывать товар.

## Возможности

- **Товары** — создание, поиск по названию и артикулу, редактирование, удаление
- **Движение товара** — приход (`in`) и расход (`out`) с автоматическим пересчётом остатка;
  нельзя списать больше, чем есть на складе
- **Отчёты** — товары ниже минимального остатка, сводка по стоимости склада
- **Экспорт** — выгрузка остатков в CSV для Excel / Google Таблиц
- Автодокументация Swagger, тесты, Docker, CI на GitHub Actions

## Стек

Python 3.11+ · FastAPI · Pydantic v2 · SQLite · pytest · Docker

## Быстрый старт

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Откройте http://127.0.0.1:8000/docs — там можно попробовать все запросы прямо в браузере.

### Через Docker

```bash
docker build -t stock-api .
docker run -p 8000:8000 -v stock-data:/data stock-api
```

## Примеры запросов

```bash
# Добавить товар
curl -X POST http://127.0.0.1:8000/products \
  -H "Content-Type: application/json" \
  -d '{"sku": "MUG-01", "name": "Кружка", "price": 1500, "quantity": 10, "min_quantity": 3}'

# Списать 8 штук
curl -X POST http://127.0.0.1:8000/movements \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "kind": "out", "quantity": 8, "comment": "Продажа"}'

# Что пора дозаказать
curl http://127.0.0.1:8000/reports/low-stock

# Скачать остатки в CSV
curl -o products.csv http://127.0.0.1:8000/export/products.csv
```

## Эндпоинты

| Метод  | Путь                    | Описание                         |
|--------|-------------------------|----------------------------------|
| GET    | `/health`               | Проверка работы сервиса          |
| GET    | `/products`             | Список товаров (`?search=`)      |
| POST   | `/products`             | Создать товар                    |
| GET    | `/products/{id}`        | Получить товар                   |
| PATCH  | `/products/{id}`        | Изменить название, цену, минимум |
| DELETE | `/products/{id}`        | Удалить товар                    |
| GET    | `/movements`            | История движений (`?product_id=`)|
| POST   | `/movements`            | Приход / расход                  |
| GET    | `/reports/low-stock`    | Товары ниже минимального остатка |
| GET    | `/reports/summary`      | Сводка по складу                 |
| GET    | `/export/products.csv`  | Выгрузка в CSV                   |

## Тесты

```bash
pip install -r requirements-dev.txt
pytest -v
```

## Структура

```
app/
├── main.py           # приложение FastAPI
├── database.py       # подключение к SQLite и схема
├── schemas.py        # Pydantic-модели
└── routers/          # products, movements, reports, export
tests/                # pytest
```

## Настройки

| Переменная      | По умолчанию | Описание          |
|-----------------|--------------|-------------------|
| `STOCK_DB_PATH` | `stock.db`   | Путь к файлу БД   |
