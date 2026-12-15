from pydantic import BaseModel

from app.models.pagination import Pagination


class GetItemViewsRequest(BaseModel):
    pagination: Pagination
