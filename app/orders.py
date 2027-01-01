
from app.database import SessionLocal
from app.models import Order


def get_order_status(order_id: str):
    db = SessionLocal()

    try:
        order = db.query(Order).filter(
            Order.order_id == order_id
        ).first()

        if order is None:
            return None

        return {
            "order_id": order.order_id,
            "patient_name": order.patient_name,
            "pharmacy_name": order.pharmacy_name,
            "status": order.status,
            "estimated_delivery": order.estimated_delivery,
            "delivery_address": order.delivery_address
        }

    finally:
        db.close()
