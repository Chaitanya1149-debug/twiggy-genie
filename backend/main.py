
from pathlib import Path
from datetime import datetime, timezone
import sqlite3
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


app = FastAPI(
    title="Twiggy Genie Commerce API",
    description="Food ordering backend for Twiggy Genie",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://twiggy-genie-frontend-900b.onrender.com"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = Path(__file__).resolve().parent / "twiggy.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS restaurants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            cuisine TEXT,
            delivery_minutes INTEGER,
            is_open INTEGER DEFAULT 1
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            restaurant_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            vegetarian INTEGER DEFAULT 0,
            allergens TEXT,
            spicy INTEGER DEFAULT 0,
            available INTEGER DEFAULT 1,
            FOREIGN KEY (restaurant_id)
                REFERENCES restaurants(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS cart_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            menu_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            UNIQUE(user_id, menu_id),
            FOREIGN KEY (menu_id) REFERENCES menu(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'placed',
            total_amount REAL NOT NULL,
            delivery_address TEXT,
            estimated_delivery_minutes INTEGER,
            created_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            menu_id INTEGER NOT NULL,
            food_name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (order_id)
                REFERENCES orders(order_id)
        )
    """)

    count = conn.execute(
        "SELECT COUNT(*) FROM restaurants"
    ).fetchone()[0]

    if count == 0:
        restaurants = [
            ("Spice Garden", "Indian", 25, 1),
            ("Green Bowl", "Healthy", 20, 1),
            ("Andhra Kitchen", "South Indian", 30, 1)
        ]

        conn.executemany("""
            INSERT INTO restaurants
            (name, cuisine, delivery_minutes, is_open)
            VALUES (?, ?, ?, ?)
        """, restaurants)

        foods = [
            (1, "Paneer Tikka", 220, 1, "dairy", 1, 1),
            (1, "Veg Biryani", 180, 1, "", 1, 1),
            (2, "Veg Salad Bowl", 150, 1, "nuts", 0, 1),
            (2, "Tofu Rice Bowl", 240, 1, "soy", 1, 1),
            (3, "Gutti Vankaya", 190, 1, "peanuts", 1, 1),
            (3, "Plain Dosa", 80, 1, "", 0, 1)
        ]

        conn.executemany("""
            INSERT INTO menu
            (restaurant_id, name, price, vegetarian,
             allergens, spicy, available)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, foods)

    conn.commit()
    conn.close()


@app.on_event("startup")
def startup():
    initialize_db()


class CartRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    menu_id: int = Field(gt=0)
    quantity: int = Field(default=1, ge=1, le=50)


class UpdateCartRequest(BaseModel):
    quantity: int = Field(ge=1, le=50)


class CheckoutRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    delivery_address: str = Field(
        default="Not provided",
        min_length=1,
        max_length=300
    )


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie Commerce API",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/restaurants")
def get_restaurants():
    conn = get_db()

    rows = conn.execute("""
        SELECT * FROM restaurants
        WHERE is_open = 1
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


@app.get("/restaurants/{restaurant_id}")
def get_restaurant(restaurant_id: int):
    conn = get_db()

    row = conn.execute("""
        SELECT * FROM restaurants
        WHERE id = ?
    """, (restaurant_id,)).fetchone()

    conn.close()

    if not row:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    return dict(row)


@app.get("/menu")
def get_menu():
    conn = get_db()

    rows = conn.execute("""
        SELECT menu.*,
               restaurants.name AS restaurant_name
        FROM menu
        JOIN restaurants
        ON menu.restaurant_id = restaurants.id
        WHERE menu.available = 1
        AND restaurants.is_open = 1
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


@app.get("/menu/{menu_id}")
def get_food(menu_id: int):
    conn = get_db()

    row = conn.execute("""
        SELECT menu.*,
               restaurants.name AS restaurant_name,
               restaurants.delivery_minutes
        FROM menu
        JOIN restaurants
        ON menu.restaurant_id = restaurants.id
        WHERE menu.id = ?
        AND menu.available = 1
        AND restaurants.is_open = 1
    """, (menu_id,)).fetchone()

    conn.close()

    if not row:
        raise HTTPException(
            status_code=404,
            detail="Food item not found"
        )

    return dict(row)


@app.get("/search")
def search_food(
    vegetarian: bool = False,
    max_price: float = 300,
    max_delivery: int = 30,
    no_peanuts: bool = False,
    spicy: bool = False
):
    if max_price < 0 or max_delivery < 0:
        raise HTTPException(
            status_code=400,
            detail="Price and delivery limits cannot be negative"
        )

    conn = get_db()

    query = """
        SELECT menu.*,
               restaurants.name AS restaurant_name,
               restaurants.delivery_minutes
        FROM menu
        JOIN restaurants
        ON menu.restaurant_id = restaurants.id
        WHERE menu.available = 1
        AND restaurants.is_open = 1
        AND menu.price <= ?
        AND restaurants.delivery_minutes <= ?
    """

    params = [max_price, max_delivery]

    if vegetarian:
        query += " AND menu.vegetarian = 1"

    if no_peanuts:
        query += """
            AND LOWER(COALESCE(menu.allergens, ''))
            NOT LIKE '%peanut%'
        """

    if spicy:
        query += " AND menu.spicy = 1"

    rows = conn.execute(query, params).fetchall()
    conn.close()

    return {
        "count": len(rows),
        "results": [dict(row) for row in rows]
    }


@app.post("/cart/add")
def add_to_cart(item: CartRequest):
    conn = get_db()

    try:
        food = conn.execute("""
            SELECT menu.id
            FROM menu
            JOIN restaurants
            ON menu.restaurant_id = restaurants.id
            WHERE menu.id = ?
            AND menu.available = 1
            AND restaurants.is_open = 1
        """, (item.menu_id,)).fetchone()

        if not food:
            raise HTTPException(
                status_code=404,
                detail="Food item unavailable"
            )

        existing = conn.execute("""
            SELECT quantity FROM cart_items
            WHERE user_id = ? AND menu_id = ?
        """, (item.user_id, item.menu_id)).fetchone()

        if existing and existing["quantity"] + item.quantity > 50:
            raise HTTPException(
                status_code=400,
                detail="Maximum quantity is 50"
            )

        conn.execute("""
            INSERT INTO cart_items
            (user_id, menu_id, quantity)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, menu_id)
            DO UPDATE SET quantity =
                quantity + excluded.quantity
        """, (item.user_id, item.menu_id, item.quantity))

        conn.commit()

        return {"message": "Food added to cart"}

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


@app.get("/cart/{user_id}")
def view_cart(user_id: str):
    conn = get_db()

    rows = conn.execute("""
        SELECT menu.id AS menu_id,
               menu.name,
               menu.price,
               cart_items.quantity,
               menu.price * cart_items.quantity AS subtotal
        FROM cart_items
        JOIN menu ON cart_items.menu_id = menu.id
        WHERE cart_items.user_id = ?
    """, (user_id,)).fetchall()

    items = [dict(row) for row in rows]
    total = sum(row["subtotal"] for row in items)

    conn.close()

    return {
        "user_id": user_id,
        "items": items,
        "total_items": sum(row["quantity"] for row in items),
        "total_amount": round(total, 2)
    }


@app.put("/cart/{user_id}/{menu_id}")
def update_cart(
    user_id: str,
    menu_id: int,
    item: UpdateCartRequest
):
    conn = get_db()

    cursor = conn.execute("""
        UPDATE cart_items
        SET quantity = ?
        WHERE user_id = ? AND menu_id = ?
    """, (item.quantity, user_id, menu_id))

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    return {"message": "Cart quantity updated"}


@app.delete("/cart/{user_id}/{menu_id}")
def remove_from_cart(user_id: str, menu_id: int):
    conn = get_db()

    cursor = conn.execute("""
        DELETE FROM cart_items
        WHERE user_id = ? AND menu_id = ?
    """, (user_id, menu_id))

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    return {"message": "Food removed from cart"}


@app.delete("/cart/{user_id}")
def clear_cart(user_id: str):
    conn = get_db()

    conn.execute("""
        DELETE FROM cart_items
        WHERE user_id = ?
    """, (user_id,))

    conn.commit()
    conn.close()

    return {"message": "Cart cleared"}


@app.post("/checkout")
def checkout(item: CheckoutRequest):
    conn = get_db()

    try:
        rows = conn.execute("""
            SELECT menu.id AS menu_id,
                   menu.name,
                   menu.price,
                   menu.available,
                   cart_items.quantity,
                   restaurants.delivery_minutes,
                   restaurants.is_open
            FROM cart_items
            JOIN menu ON cart_items.menu_id = menu.id
            JOIN restaurants
                ON menu.restaurant_id = restaurants.id
            WHERE cart_items.user_id = ?
        """, (item.user_id,)).fetchall()

        if not rows:
            raise HTTPException(
                status_code=400,
                detail="Your cart is empty"
            )

        for row in rows:
            if not row["available"] or not row["is_open"]:
                raise HTTPException(
                    status_code=400,
                    detail=f"{row['name']} is unavailable"
                )

        total = sum(
            row["price"] * row["quantity"]
            for row in rows
        )

        delivery_time = max(
            row["delivery_minutes"] for row in rows
        )

        order_id = "TWG-" + uuid.uuid4().hex[:10].upper()

        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        conn.execute("""
            INSERT INTO orders (
                order_id,
                user_id,
                status,
                total_amount,
                delivery_address,
                estimated_delivery_minutes,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            order_id,
            item.user_id,
            "placed",
            round(total, 2),
            item.delivery_address,
            delivery_time,
            created_at
        ))

        for row in rows:
            subtotal = row["price"] * row["quantity"]

            conn.execute("""
                INSERT INTO order_items (
                    order_id,
                    menu_id,
                    food_name,
                    price,
                    quantity,
                    subtotal
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                order_id,
                row["menu_id"],
                row["name"],
                row["price"],
                row["quantity"],
                subtotal
            ))

        conn.execute("""
            DELETE FROM cart_items
            WHERE user_id = ?
        """, (item.user_id,))

        conn.commit()

        return {
            "message": "Order placed successfully",
            "order_id": order_id,
            "status": "placed",
            "total_amount": round(total, 2),
            "estimated_delivery_minutes": delivery_time
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


@app.get("/orders/{order_id}")
def get_order(order_id: str):
    conn = get_db()

    order = conn.execute("""
        SELECT * FROM orders
        WHERE order_id = ?
    """, (order_id,)).fetchone()

    if not order:
        conn.close()
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    items = conn.execute("""
        SELECT * FROM order_items
        WHERE order_id = ?
    """, (order_id,)).fetchall()

    conn.close()

    return {
        "order": dict(order),
        "items": [dict(row) for row in items]
    }


@app.get("/orders/user/{user_id}")
def get_user_orders(user_id: str):
    conn = get_db()

    orders = conn.execute("""
        SELECT * FROM orders
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,)).fetchall()

    conn.close()

    return {
        "user_id": user_id,
        "orders": [dict(row) for row in orders]
    }


@app.post("/orders/{order_id}/simulate")
def simulate_order_status(order_id: str):
    conn = get_db()

    try:
        order = conn.execute("""
            SELECT status FROM orders
            WHERE order_id = ?
        """, (order_id,)).fetchone()

        if not order:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        stages = [
            "placed",
            "confirmed",
            "preparing",
            "out_for_delivery",
            "delivered"
        ]

        current_status = order["status"]

        if current_status not in stages:
            raise HTTPException(
                status_code=400,
                detail="Invalid order status"
            )

        current_index = stages.index(current_status)

        if current_index == len(stages) - 1:
            return {
                "order_id": order_id,
                "status": "delivered",
                "message": "Order already delivered"
            }

        next_status = stages[current_index + 1]

        conn.execute("""
            UPDATE orders
            SET status = ?
            WHERE order_id = ?
        """, (next_status, order_id))

        conn.commit()

        return {
            "order_id": order_id,
            "previous_status": current_status,
            "current_status": next_status,
            "message": "Order status updated"
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
