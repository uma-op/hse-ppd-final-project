from pydantic import BaseModel, Field

from app.models.pagination import Pagination

FEEDBACK_CONTENT_MAX_LENGTH = 2000


class CreateFeedbackRequest(BaseModel):
    order_part_id: int
    content: str = Field(min_length=1, max_length=FEEDBACK_CONTENT_MAX_LENGTH)
    rating: int = Field(ge=1, le=5)


class GetFeedbacksRequest(BaseModel):
    order_part_id: int | None = Field(default=None)
    item_id: int | None = Field(default=None)
    user_id: int | None = Field(default=None)

    pagination: Pagination
