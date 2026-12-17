from pydantic import BaseModel

from app.models.pagination import Pagination


class GetItemViewsRequest(BaseModel):
    """Страница истории просмотров текущего пользователя."""

    pagination: Pagination
