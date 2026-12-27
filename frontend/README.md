# 🍔 Twiggy Genie – AI-Powered Food Ordering Assistant

Twiggy Genie is a food ordering assistant that helps users explore restaurants, browse menus, add food items to their cart, place orders, and track order status.

## 🚀 Features

- View available restaurants.
- Browse restaurant menus.
- Search and explore food items.
- Add items to the shopping cart.
- View cart items and total price.
- Place food orders through checkout.
- Generate unique order IDs.
- Track order status.
- Simulate order progress from Placed to Delivered.

## 🛠️ Technologies Used

**Frontend**
- React.js
- Vite
- JavaScript
- CSS

**Backend**
- Python
- FastAPI
- SQLite

**Integration**
- Model Context Protocol (MCP)
- REST API

## 📂 Project Structure

```text
twiggy-genie/
│
├── backend/
│   ├── main.py
│   ├── mcp_server.py
│   └── twiggy.db
│
├── data/
│
├── frontend/
│   ├── public/
│   └── src/
│
├── mcp_server.py
└── README.md
```

## ⚙️ How to Run the Project

### 1. Start the Backend

Open PowerShell in the project root and run:

```powershell
python -m uvicorn backend.main:app --reload --port 8000
```

Backend URL: http://127.0.0.1:8000

API Documentation: http://127.0.0.1:8000/docs

### 2. Start the Frontend

Open another terminal:

```powershell
cd frontend
npm run dev
```

Open the frontend URL shown in the terminal, usually:

http://localhost:5173/

## 📦 Order Workflow

1. Select a restaurant.
2. Browse the food menu.
3. Add food items to the cart.
4. Enter the delivery address.
5. Place the order.
6. Track the order using its unique order ID.
7. Simulate order status updates.

Order status flow:

Placed → Confirmed → Preparing → Out for Delivery → Delivered

**Note:** Order tracking and delivery status are simulated for this project.

## 🎯 Project Objective

To demonstrate a convenient food ordering experience by combining a React frontend, Python backend, database storage, and MCP-based tool integration.

## 👨‍💻 Project

**Name:** Twiggy Genie

**Category:** AI-Powered Food Ordering Assistant
