from app.db.base import Base

from sqlalchemy import String, ForeignKey, Float, CheckConstraint, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Carts(Base):
    __tablename__ = "carts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))

    user = relationship("Users", back_populates="cart")
    orders = relationship("Orders", back_populates="cart")
