from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import json
import os

app = FastAPI(title="Orders API")

DATA_FILE = "orders.json"

# Order data model
class Order(BaseModel):
    order_id: int
    customer_name: str
    product: str
    quantity: int

# Utility: load data
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

# Utility: save data
def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# POST - insert new order
@app.post("/order")
def add_order(order: Order):
    data = load_data()
    oid = str(order.order_id)

    if oid in data:
        raise HTTPException(status_code=400, detail="Order ID already exists")

    data[oid] = order.dict()
    save_data(data)
    return {"message": "Order added successfully", "order": order}

# GET - retrieve order by ID
@app.get("/order/{order_id}")
def get_order(order_id: int):
    data = load_data()
    oid = str(order_id)

    if oid not in data:
        raise HTTPException(status_code=404, detail="Order not found")

    return data[oid]
