from app.db.base import Base

from sqlalchemy import CheckConstraint, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column


class OrderPart(Base):
    """Позиция заказа: товар и положительное количество."""

    __tablename__ = "order_parts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id"))
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    quantity: Mapped[int] = mapped_column(Integer)

    __table_args__ = (
        CheckConstraint(quantity > 0, name="ck_order_parts_quantity_is_positive"),
    )
