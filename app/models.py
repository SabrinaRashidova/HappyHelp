
from typing import Optional
from datetime import datetime

from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    order_id: Mapped[str] = mapped_column(
        String,
        primary_key=True
    )

    patient_name: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    pharmacy_name: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    estimated_delivery: Mapped[Optional[str]] = mapped_column(
        String,
        nullable=True
    )

    delivery_address: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    created_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
