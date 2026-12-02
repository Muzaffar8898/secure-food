
from datetime import datetime, timezone
from sqlalchemy import (
    String, Integer, DateTime, ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True
    )
    password_hash: Mapped[str] = mapped_column(
        String(255)
    )
    role: Mapped[str] = mapped_column(
        String(30), default="customer"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), index=True
    )
    restaurant_id: Mapped[str] = mapped_column(
        String(100)
    )
    item_name: Mapped[str] = mapped_column(
        String(200)
    )
    quantity: Mapped[int] = mapped_column(
        Integer
    )
    status: Mapped[str] = mapped_column(
        String(30), default="PLACED"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
