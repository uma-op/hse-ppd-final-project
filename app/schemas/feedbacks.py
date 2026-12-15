from app.db.base import Base

from sqlalchemy import String, ForeignKey, Float, CheckConstraint, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Feedback(Base):
    __tablename__ = "feedbacks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    item_id: Mapped[int] = mapped_column(Integer, ForeignKey("items.id"))
    content: Mapped[str] = mapped_column(String)
