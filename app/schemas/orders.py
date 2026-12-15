from app.db.base import Base

from sqlalchemy import String, ForeignKey, Float, CheckConstraint, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    item_id: Mapped[int] = mapped_column(Integer, ForeignKey("items.id"))
    cart_id: Mapped[int] = mapped_column(Integer, ForeignKey("carts.id"))
    amount: Mapped[int] = mapped_column(Integer)

    __table_args__ = (CheckConstraint(amount > 0, "ck_orders_amount_is_non_negative"),)
