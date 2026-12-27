
import { useEffect, useState } from "react";
import "./App.css";

const API = "https://twiggy-genie-uyyl.onrender.com";

function App() {
  const [restaurants, setRestaurants] = useState([]);
  const [menu, setMenu] = useState([]);
  const [cart, setCart] = useState(null);
  const [userId] = useState("user001");
  const [message, setMessage] = useState("");
  const [address, setAddress] = useState("");
  const [order, setOrder] = useState(null);
  const [tracking, setTracking] = useState(null);
  const [loading, setLoading] = useState(false);

  async function loadRestaurants() {
    try {
      const response = await fetch(`${API}/restaurants`);
      const data = await response.json();
      setRestaurants(Array.isArray(data) ? data : data.restaurants || []);
    } catch {
      setMessage("Could not connect to backend.");
    }
  }

  async function loadMenu() {
    try {
      const response = await fetch(`${API}/menu`);
      const data = await response.json();
      setMenu(Array.isArray(data) ? data : data.items || data.menu || []);
    } catch {
      setMessage("Could not load menu.");
    }
  }

  async function loadCart() {
    try {
      const response = await fetch(`${API}/cart/${userId}`);
      if (!response.ok) throw new Error();
      setCart(await response.json());
    } catch {
      setMessage("Could not load cart.");
    }
  }

  async function addToCart(item) {
    try {
      const response = await fetch(`${API}/cart/add`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id: userId,
          menu_id: item.id ?? item.menu_id,
          quantity: 1
        })
      });

      if (!response.ok) throw new Error();

      setMessage(`${item.name} added to cart!`);
      await loadCart();
    } catch {
      setMessage("Could not add item. Check the backend.");
    }
  }

  async function checkout() {
    if (!cart?.items?.length) {
      setMessage("Your cart is empty.");
      return;
    }

    if (!address.trim()) {
      setMessage("Please enter your delivery address.");
      return;
    }

    setLoading(true);

    try {
      const response = await fetch(`${API}/checkout`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id: userId,
          delivery_address: address
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Checkout failed.");
      }

      setOrder(data);
      setTracking(null);
      setMessage("Your order has been placed successfully!");
      await loadCart();
    } catch (error) {
      setMessage(error.message || "Checkout failed.");
    } finally {
      setLoading(false);
    }
  }

  async function trackOrder() {
    if (!order?.order_id) return;

    try {
      const response = await fetch(
        `${API}/orders/${order.order_id}`
      );

      const data = await response.json();

      if (!response.ok) throw new Error(data.detail || "Tracking failed.");

      setTracking(data);
      setMessage("Order details updated.");
    } catch (error) {
      setMessage(error.message || "Could not track order.");
    }
  }

  async function updateOrderStatus() {
    if (!order?.order_id) return;

    try {
      const response = await fetch(
        `${API}/orders/${order.order_id}/simulate`,
        { method: "POST" }
      );

      const data = await response.json();

      if (!response.ok) throw new Error(data.detail || "Status update failed.");

      await trackOrder();
      setMessage(`Order status: ${data.current_status || data.status}`);
    } catch (error) {
      setMessage(error.message || "Could not update order status.");
    }
  }

  useEffect(() => {
    loadRestaurants();
    loadMenu();
    loadCart();
  }, []);

  return (
    <div className="app">
      <header className="header">
        <h1>🍃 Twiggy Genie</h1>
        <p>Your smart food ordering assistant</p>
        <a href="#cart">🛒 My Cart</a>
      </header>

      <main>
        <section className="hero">
          <h2>Good food. Great mood.</h2>
          <p>Discover delicious food from your favourite restaurants.</p>
        </section>

        {message && <p className="message">{message}</p>}

        <section>
          <h2>🍽️ Restaurants</h2>
          <div className="grid">
            {restaurants.map((restaurant, index) => (
              <div className="card" key={restaurant.id ?? index}>
                <h3>{restaurant.name}</h3>
                <p>{restaurant.cuisine}</p>
                <p>⏱️ {restaurant.delivery_minutes ?? 25} min</p>
              </div>
            ))}
          </div>
        </section>

        <section>
          <h2>🥗 Explore Menu</h2>
          <div className="grid">
            {menu.map((item, index) => (
              <div className="card food-card" key={item.id ?? index}>
                <h3>{item.name}</h3>
                <p>₹{item.price}</p>
                <button onClick={() => addToCart(item)}>
                  Add to Cart
                </button>
              </div>
            ))}
          </div>
        </section>

        <section id="cart" className="cart">
          <h2>🛒 Your Cart</h2>

          {cart?.items?.length ? (
            <>
              {cart.items.map((item, index) => (
                <p key={index}>
                  {item.name} × {item.quantity} — ₹{item.subtotal}
                </p>
              ))}

              <h3>Total: ₹{cart.total_amount}</h3>

              <h3>📍 Delivery Address</h3>
              <input
                type="text"
                placeholder="Enter your delivery address"
                value={address}
                onChange={(e) => setAddress(e.target.value)}
              />

              <button onClick={checkout} disabled={loading}>
                {loading ? "Placing Order..." : "Place Order"}
              </button>
            </>
          ) : (
            <p>Your cart is empty.</p>
          )}

          <button onClick={loadCart}>Refresh Cart</button>
        </section>

        {order && (
          <section className="cart">
            <h2>🎉 Order Confirmation</h2>
            <p>Order ID: {order.order_id}</p>
            <p>Status: {order.status}</p>
            <p>Total: ₹{order.total_amount}</p>
            <p>Estimated delivery: {order.estimated_delivery_minutes} minutes</p>

            <button onClick={trackOrder}>
              Track My Order
            </button>

            {tracking && (
              <div>
                <h3>📦 Order Tracking</h3>
                <p>Order ID: {tracking.order.order_id}</p>
                <p>Current Status: {tracking.order.status}</p>
                <p>Delivery Address: {tracking.order.delivery_address}</p>

                <button onClick={updateOrderStatus}>
                  Simulate Next Status
                </button>
              </div>
            )}
          </section>
        )}
      </main>

      <footer>Made with ❤️ by Twiggy Genie</footer>
    </div>
  );
}

export default App;
