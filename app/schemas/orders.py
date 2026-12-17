from datetime import datetime

from app.db.base import Base

from sqlalchemy import CheckConstraint, DateTime, Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column


class Order(Base):
    """Заказ пользователя. Пустой placement_timestamp означает корзину."""

    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    placement_timestamp: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    total_price: Mapped[float] = mapped_column(Float)

    __table_args__ = (
        CheckConstraint(total_price >= 0, name="ck_orders_total_price_is_non_negative"),
    )
