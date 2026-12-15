from app.db.base import Base

from sqlalchemy import String, ForeignKey, Float, CheckConstraint, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(32))
