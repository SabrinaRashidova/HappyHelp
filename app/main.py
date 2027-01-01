from fastapi import FastAPI, HTTPException

from fastapi import FastAPI
from sqlalchemy import text
from app.database import engine
from app.orders import create_delivery_issue, get_order_status,mark_order_ready


app = FastAPI(
    title="HappyHelp API",
    description = "A voice AI assisstant for pharmacy delivery support",
    version = "1.0.0"
)

@app.get("/")
def home():
    return {"message": "Welcome to HappyHelp!"}

@app.get("/test-db")
def test_db():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
            return {"message": "Successfully connected to Supabase!"}
    except Exception as e:
        return {"error": str(e)}
    
    
@app.get("/orders/{order_id}")
def order_status(order_id: str):
    order = get_order_status(order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order

@app.post("/orders/{order_id}/ready")
def mark_ready(order_id: str):
    order = mark_order_ready(order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order

@app.post("/orders/{order_id}/issues")
def report_delivery_issue(order_id: str, description: str):
    issue = create_delivery_issue(order_id, description)

    if issue is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return issue