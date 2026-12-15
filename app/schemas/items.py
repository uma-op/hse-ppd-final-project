from app.db.base import Base

from sqlalchemy import String, ForeignKey, Float, CheckConstraint, Integer
from sqlalchemy.orm import Mapped, mapped_column


class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(256))
    category_id = mapped_column(ForeignKey("categories.id"))
    price: Mapped[float] = mapped_column(Float)
    rating: Mapped[int] = mapped_column(Integer)

    __table_args__ = (
        CheckConstraint(price >= 0, name="ck_items_price_is_non_negative"),
        CheckConstraint(rating.between(0, 100), name="ck_items_rating_boundaries"),
    )
