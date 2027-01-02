
from app.database import SessionLocal
from app.models import DeliveryIssue, Order


def get_order_status(order_id: str):
    """Retrieve an order's current status using its order ID."""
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


def mark_order_ready(order_id: str):
    db = SessionLocal()

    try:
        order = db.query(Order).filter(
            Order.order_id == order_id
        ).first()

        if order is None:
            return None

        order.status = "ready_for_pickup"

        db.commit()
        db.refresh(order)

        return {
              "order_id": order.order_id,
            "status": order.status
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def create_delivery_issue(order_id: str,description: str):
    db = SessionLocal()

    try:
        order = db.query(Order).filter(
            Order.order_id == order_id
        ).first()

        if order is None:
            return None

        issue = DeliveryIssue(
            order_id=order_id,
            description=description
        )

        db.add(issue)
        db.commit()
        db.refresh(issue)

        return {
            "issue_id": issue.issue_id,
            "order_id": issue.order_id,
            "description": issue.description,
            "status": issue.status
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def verify_patient(order_id: str, patient_name: str):
    db = SessionLocal()

    try:
        order = db.query(Order).filter(
            Order.order_id == order_id,
            Order.patient_name.ilike(patient_name.strip())
        ).first()

        if order is None:
            return False

        return True

    finally:
        db.close()

def get_verified_order_status(order_id: str, patient_name: str):
    is_verified = verify_patient(order_id, patient_name)

    if not is_verified:
        return {
            "verified": False,
            "message": "Patient verification failed."
        }

    order = get_order_status(order_id)

    return {
        "verified": True,
        "order": order
    }