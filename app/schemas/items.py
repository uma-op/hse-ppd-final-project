from app.db.base import Base

from sqlalchemy import CheckConstraint, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column


class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(256))
    price: Mapped[float] = mapped_column(Float)
    rating: Mapped[float | None] = mapped_column(Float)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))

    __table_args__ = (
        CheckConstraint(price >= 0, name="ck_items_price_is_non_negative"),
        CheckConstraint(rating.between(1, 5), name="ck_items_rating_boundaries"),
    )
