from pydantic import BaseModel, Field

from app.models.pagination import Pagination


class GetOrdersRequest(BaseModel):
    """Фильтр заказов: True — оформленные, False — корзина, пусто — все."""

    placed: bool | None = Field(default=None)

    pagination: Pagination
