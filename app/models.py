from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

class Order(Base):
    __tablename__ = "orders"

    order_id: Mapped[str] = mapped_column(
        String,
        primary_key=True
    )

    patient_name: Mapped[str] = mapped_column(String)
    pharmacy_name: Mapped[str] = mapped_column(String)

    status: Mapped[str] = mapped_column(String)

    estimated_delivery: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    delivery_address: Mapped[str] = mapped_column(String)

    created_at: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )