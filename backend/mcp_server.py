
import requests
from fastmcp import FastMCP

API_URL = "http://127.0.0.1:8000"

mcp = FastMCP("Twiggy Genie")


@mcp.tool()
def list_restaurants():
    """List available restaurants."""
    return requests.get(f"{API_URL}/restaurants").json()


@mcp.tool()
def get_menu():
    """Get all food items."""
    return requests.get(f"{API_URL}/menu").json()


@mcp.tool()
def search_food(vegetarian: bool = False, max_price: float = 0):
    """Search food by vegetarian preference and maximum price."""
    params = {"vegetarian": vegetarian}
    if max_price > 0:
        params["max_price"] = max_price
    return requests.get(f"{API_URL}/search", params=params).json()


@mcp.tool()
def add_to_cart(user_id: str, menu_id: int, quantity: int = 1):
    """Add food to cart."""
    return requests.post(
        f"{API_URL}/cart/add",
        json={
            "user_id": user_id,
            "menu_id": menu_id,
            "quantity": quantity
        }
    ).json()


@mcp.tool()
def view_cart(user_id: str):
    """View shopping cart."""
    return requests.get(f"{API_URL}/cart/{user_id}").json()


@mcp.tool()
def checkout(user_id: str, delivery_address: str):
    """Place an order."""
    return requests.post(
        f"{API_URL}/checkout",
        json={
            "user_id": user_id,
            "delivery_address": delivery_address
        }
    ).json()


@mcp.tool()
def track_order(order_id: str):
    """Track an order."""
    return requests.get(f"{API_URL}/orders/{order_id}").json()


@mcp.tool()
def order_history(user_id: str):
    """View previous orders."""
    return requests.get(f"{API_URL}/orders/user/{user_id}").json()


@mcp.tool()
def simulate_order_status(order_id: str):
    """Advance order status for testing."""
    return requests.post(
        f"{API_URL}/orders/{order_id}/simulate"
    ).json()


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8001
    )
