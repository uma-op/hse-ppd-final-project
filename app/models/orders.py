from pydantic import BaseModel, Field

from app.models.pagination import Pagination


class GetOrdersRequest(BaseModel):
    placed: bool | None = Field(default=None)

    pagination: Pagination
