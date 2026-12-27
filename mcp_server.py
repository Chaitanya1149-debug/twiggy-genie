import requests
from fastmcp import FastMCP

mcp = FastMCP("Twiggy Genie")
API = "http://127.0.0.1:8000"

@mcp.tool()
def list_restaurants():
    """List restaurants."""
    return requests.get(f"{API}/restaurants").json()

@mcp.tool()
def get_menu():
    """List food items."""
    return requests.get(f"{API}/menu").json()

@mcp.tool()
def search_food(max_price: float = 0):
    """Search food by maximum price."""
    params = {"max_price": max_price} if max_price > 0 else {}
    return requests.get(f"{API}/search", params=params).json()

@mcp.tool()
def view_cart(user_id: str):
    """View cart."""
    return requests.get(f"{API}/cart/{user_id}").json()

@mcp.tool()
def add_to_cart(user_id: str, menu_id: int, quantity: int = 1):
    """Add food to cart."""
    return requests.post(f"{API}/cart/add", json={
        "user_id": user_id,
        "menu_id": menu_id,
        "quantity": quantity
    }).json()

@mcp.tool()
def checkout(user_id: str, delivery_address: str):
    """Place an order."""
    return requests.post(f"{API}/checkout", json={
        "user_id": user_id,
        "delivery_address": delivery_address
    }).json()

@mcp.tool()
def track_order(order_id: str):
    """Track order."""
    return requests.get(f"{API}/orders/{order_id}").json()

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8001)
