from app.db.base import Base

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column


class Category(Base):
    """Категория товаров."""

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(32))
