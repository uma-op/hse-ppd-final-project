from pydantic import BaseModel, Field

from app.models.pagination import Pagination

FEEDBACK_CONTENT_MAX_LENGTH = 2000


class CreateFeedbackRequest(BaseModel):
    user_id: int
    item_id: int
    content: str = Field(min_length=1, max_length=FEEDBACK_CONTENT_MAX_LENGTH)


class GetFeedbacksRequest(BaseModel):
    user_id: int | None = Field(default=None)
    item_id: int | None = Field(default=None)

    pagination: Pagination


class GetFeedbackRequest(BaseModel):
    pass


class UpdateFeedbackRequest(BaseModel):
    id: int
    user_id: int | None = Field(default=None)
    item_id: int | None = Field(default=None)
    content: str | None = Field(
        default=None, min_length=1, max_length=FEEDBACK_CONTENT_MAX_LENGTH
    )


class DeleteFeedbackRequest(BaseModel):
    pass
