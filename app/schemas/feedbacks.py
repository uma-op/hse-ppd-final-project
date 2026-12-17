from datetime import datetime

from app.db.base import Base

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column


class Feedback(Base):
    """Отзыв на позицию заказа: непустой текст и оценка от 1 до 5."""

    __tablename__ = "feedbacks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_part_id: Mapped[int] = mapped_column(ForeignKey("order_parts.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    content: Mapped[str] = mapped_column(String)
    rating: Mapped[int] = mapped_column(Integer)

    __table_args__ = (
        CheckConstraint(
            func.length(content) > 0, name="ck_feedbacks_content_is_not_empty"
        ),
        CheckConstraint(rating.between(1, 5), name="ck_feedbacks_rating_boundaries"),
    )
