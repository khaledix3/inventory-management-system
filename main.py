from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import text

from database import engine


app = FastAPI(title="Inventory Management API")


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    price: float = Field(gt=0)
    quantity: int = Field(ge=0)


class ProductUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    price: float = Field(gt=0)


@app.get("/")
def home():
    return {"message": "Inventory System is running!"}


@app.get("/products")
def get_products():
    with engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT id, name, price, quantity
                FROM products
                ORDER BY id
            """)
        )
        return [dict(row._mapping) for row in result]


# Keep static /products routes before /products/{product_id}
@app.get("/products/low-stock")
def get_low_stock_products(limit: int = Query(default=5, ge=0)):
    with engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT id, name, price, quantity
                FROM products
                WHERE quantity <= :limit
                ORDER BY quantity ASC, id ASC
            """),
            {"limit": limit},
        )
        return [dict(row._mapping) for row in result]


@app.get("/products/search")
def search_products(name: str = Query(min_length=1)):
    with engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT id, name, price, quantity
                FROM products
                WHERE name ILIKE :search_name
                ORDER BY id
            """),
            {"search_name": f"%{name}%"},
        )
        return [dict(row._mapping) for row in result]


@app.post("/products")
def create_product(product: ProductCreate):
    with engine.begin() as connection:
        result = connection.execute(
            text("""
                INSERT INTO products (name, price, quantity)
                VALUES (:name, :price, :quantity)
                RETURNING id, name, price, quantity
            """),
            {
                "name": product.name,
                "price": product.price,
                "quantity": product.quantity,
            },
        )

        created_product = result.mappings().first()

    return dict(created_product)


@app.put("/products/{product_id}")
def update_product(product_id: int, updated_product: ProductUpdate):
    with engine.begin() as connection:
        result = connection.execute(
            text("""
                UPDATE products
                SET name = :name,
                    price = :price
                WHERE id = :product_id
                RETURNING id, name, price, quantity
            """),
            {
                "product_id": product_id,
                "name": updated_product.name,
                "price": updated_product.price,
            },
        )

        product = result.mappings().first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return dict(product)


@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    with engine.begin() as connection:
        existing_product = connection.execute(
            text("""
                SELECT id
                FROM products
                WHERE id = :product_id
            """),
            {"product_id": product_id},
        ).first()

        if not existing_product:
            raise HTTPException(status_code=404, detail="Product not found")

        movement = connection.execute(
            text("""
                SELECT id
                FROM stock_movements
                WHERE product_id = :product_id
                LIMIT 1
            """),
            {"product_id": product_id},
        ).first()

        if movement:
            raise HTTPException(
                status_code=409,
                detail="Cannot delete product because it has stock movements",
            )

        connection.execute(
            text("""
                DELETE FROM products
                WHERE id = :product_id
            """),
            {"product_id": product_id},
        )

    return {"message": "Product deleted successfully"}


@app.post("/products/{product_id}/stock-in")
def stock_in(product_id: int, amount: int = Query(gt=0)):
    with engine.begin() as connection:
        result = connection.execute(
            text("""
                UPDATE products
                SET quantity = quantity + :amount
                WHERE id = :product_id
                RETURNING id, name, price, quantity
            """),
            {
                "product_id": product_id,
                "amount": amount,
            },
        )

        updated_product = result.mappings().first()

        if not updated_product:
            raise HTTPException(status_code=404, detail="Product not found")

        connection.execute(
            text("""
                INSERT INTO stock_movements (
                    product_id,
                    movement_type,
                    amount
                )
                VALUES (
                    :product_id,
                    'stock_in',
                    :amount
                )
            """),
            {
                "product_id": product_id,
                "amount": amount,
            },
        )

    return dict(updated_product)


@app.post("/products/{product_id}/stock-out")
def stock_out(product_id: int, amount: int = Query(gt=0)):
    with engine.begin() as connection:
        result = connection.execute(
            text("""
                UPDATE products
                SET quantity = quantity - :amount
                WHERE id = :product_id
                  AND quantity >= :amount
                RETURNING id, name, price, quantity
            """),
            {
                "product_id": product_id,
                "amount": amount,
            },
        )

        updated_product = result.mappings().first()

        if not updated_product:
            existing_product = connection.execute(
                text("""
                    SELECT id
                    FROM products
                    WHERE id = :product_id
                """),
                {"product_id": product_id},
            ).first()

            if not existing_product:
                raise HTTPException(status_code=404, detail="Product not found")

            raise HTTPException(status_code=400, detail="Not enough stock")

        connection.execute(
            text("""
                INSERT INTO stock_movements (
                    product_id,
                    movement_type,
                    amount
                )
                VALUES (
                    :product_id,
                    'stock_out',
                    :amount
                )
            """),
            {
                "product_id": product_id,
                "amount": amount,
            },
        )

    return dict(updated_product)


@app.get("/stock-movements")
def get_stock_movements(
    product_id: int | None = None,
    movement_type: str | None = None,
):
    query = """
        SELECT
            id,
            product_id,
            movement_type,
            amount,
            created_at
        FROM stock_movements
    """

    conditions = []
    params = {}

    if product_id is not None:
        conditions.append("product_id = :product_id")
        params["product_id"] = product_id

    if movement_type is not None:
        conditions.append("movement_type = :movement_type")
        params["movement_type"] = movement_type

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY id"

    with engine.connect() as connection:
        result = connection.execute(text(query), params)
        return [dict(row._mapping) for row in result]


@app.get("/stock-movements/recent")
def get_recent_stock_movements():
    with engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT
                    stock_movements.id,
                    stock_movements.product_id,
                    products.name AS product_name,
                    stock_movements.movement_type,
                    stock_movements.amount,
                    stock_movements.created_at
                FROM stock_movements
                JOIN products
                  ON stock_movements.product_id = products.id
                ORDER BY stock_movements.created_at DESC
                LIMIT 5
            """)
        )

        return [dict(row._mapping) for row in result]


@app.get("/inventory-summary")
def inventory_summary():
    with engine.connect() as connection:
        row = connection.execute(
            text("""
                SELECT
                    COUNT(*) AS total_products,
                    COALESCE(SUM(quantity), 0) AS total_quantity,
                    COALESCE(SUM(price * quantity), 0) AS inventory_value,
                    COUNT(*) FILTER (WHERE quantity <= 5) AS low_stock_products
                FROM products
            """)
        ).mappings().one()

    return dict(row)


@app.get("/reports/most-active-products")
def get_most_active_products():
    with engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT
                    products.id,
                    products.name,
                    SUM(stock_movements.amount) AS total_movement
                FROM stock_movements
                JOIN products
                  ON stock_movements.product_id = products.id
                GROUP BY products.id, products.name
                ORDER BY total_movement DESC, products.id ASC
            """)
        )

        return [dict(row._mapping) for row in result]
