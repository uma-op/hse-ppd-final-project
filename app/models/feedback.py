from pydantic import BaseModel, Field

from app.models.pagination import Pagination

FEEDBACK_CONTENT_MAX_LENGTH = 2000


class CreateFeedbackRequest(BaseModel):
    """Отзыв на позицию оформленного заказа: текст и оценка от 1 до 5."""

    order_part_id: int
    content: str = Field(min_length=1, max_length=FEEDBACK_CONTENT_MAX_LENGTH)
    rating: int = Field(ge=1, le=5)


class GetFeedbacksRequest(BaseModel):
    """Фильтры списка отзывов по позиции, товару и автору."""

    order_part_id: int | None = Field(default=None)
    item_id: int | None = Field(default=None)
    user_id: int | None = Field(default=None)

    pagination: Pagination
